"""
攻略种草节点
提供旅游攻略、热门推荐、拍照打卡点
"""
import os
import json
from typing import Dict, Any, List, Union
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient, KnowledgeClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import TravelGuideInput, TravelGuideOutput


def get_text_content(content: Union[str, List[Union[str, Dict[str, Any]]]]) -> str:
    """安全地从AIMessage.content中提取文本内容"""
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        text_parts: List[str] = []
        for item in content:
            if isinstance(item, str):
                text_parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        return " ".join(text_parts)
    return str(content)


def travel_guide_node(
    state: TravelGuideInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TravelGuideOutput:
    """
    title: 攻略种草
    desc: 提供桐庐旅游攻略、热门推荐、拍照打卡点、美食指南等
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/travel_guide_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索攻略信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    
    search_queries = []
    if state.scenic_spot:
        search_queries.append(f"{state.scenic_spot} 攻略 游玩路线")
    
    if state.guide_type == "food":
        search_queries.append("桐庐美食 特色餐厅 推荐")
    elif state.guide_type == "photo":
        search_queries.append("桐庐 拍照打卡 景点")
    elif state.guide_type == "tips":
        search_queries.append("桐庐旅游 注意事项 小贴士")
    else:
        search_queries.append("桐庐旅游攻略 推荐")
    
    knowledge_context = ""
    for query in search_queries:
        search_response = knowledge_client.search(
            query=query,
            top_k=3,
            min_score=0.2
        )
        
        if search_response.code == 0 and search_response.chunks:
            knowledge_parts: List[str] = []
            for chunk in search_response.chunks:
                if chunk.content:
                    knowledge_parts.append(chunk.content)
            knowledge_context += "\n\n".join(knowledge_parts) + "\n\n"
    
    if not knowledge_context:
        knowledge_context = """
桐庐旅游攻略：
- 必游景点：瑶琳仙境、大奇山、严子陵钓台
- 特色美食：桐庐三宝、农家土鸡、富春江鱼
- 拍照打卡：瑶琳溶洞、富春江景、古村落
- 游玩建议：建议安排2-3天，避开节假日高峰
"""
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        scenic_spot=state.scenic_spot,
        guide_type=state.guide_type,
        knowledge_context=knowledge_context
    )
    
    # 构建消息
    messages = []
    messages.append(SystemMessage(content=sp))
    messages.append(HumanMessage(content=user_prompt))
    
    # 调用大模型
    client = LLMClient(ctx=ctx)
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.8),
        max_completion_tokens=llm_config.get("max_completion_tokens", 1500)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 从响应中提取推荐景点
    recommended_spots: List[str] = []
    tips: List[str] = []
    photo_spots: List[str] = []
    
    lines = response_text.split("\n")
    current_section = ""
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 识别章节
        if "推荐" in line and "景点" in line:
            current_section = "spots"
        elif "拍照" in line or "打卡" in line:
            current_section = "photo"
        elif "小贴士" in line or "建议" in line or "注意" in line:
            current_section = "tips"
        
        # 根据章节提取内容
        if current_section == "spots":
            if "：" in line or "-" in line or "·" in line:
                spot_name = line.split("：")[0].split("-")[0].split("·")[0].strip()
                if spot_name and len(spot_name) < 20:
                    recommended_spots.append(spot_name)
        elif current_section == "photo":
            if "：" in line or "-" in line or "·" in line:
                photo_name = line.split("：")[0].split("-")[0].split("·")[0].strip()
                if photo_name and len(photo_name) < 20:
                    photo_spots.append(photo_name)
        elif current_section == "tips":
            if line.startswith("-") or line.startswith("•") or line.startswith("·"):
                tip_text = line.lstrip("-•·").strip()
                if tip_text:
                    tips.append(tip_text)
    
    # 如果没有提取到内容，从响应中简单提取
    if not recommended_spots:
        for line in lines:
            if "瑶琳" in line or "大奇山" in line or "钓台" in line or "古村" in line:
                recommended_spots.append(line.split("，")[0].strip())
    
    if not tips:
        tips = ["建议提前预订门票", "注意景区开放时间", "带好防晒用品"]
    
    if not photo_spots:
        photo_spots = ["瑶琳仙境溶洞", "富春江江景", "古村落建筑"]
    
    # 攻略内容使用LLM响应
    guide_content = response_text
    
    return TravelGuideOutput(
        guide_content=guide_content,
        recommended_spots=recommended_spots[:5],
        tips=tips[:5],
        photo_spots=photo_spots[:5]
    )
