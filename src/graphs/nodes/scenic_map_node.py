"""
景点地图节点
展示桐庐景点分布，提供路线建议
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
from graphs.state import ScenicMapInput, ScenicMapOutput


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


def scenic_map_node(
    state: ScenicMapInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ScenicMapOutput:
    """
    title: 景点地图
    desc: 展示桐庐景点分布，提供游玩路线建议
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/scenic_map_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索景点位置信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    search_response = knowledge_client.search(
        query=f"{state.area} 景点位置 地址 交通",
        table_names=["tonglu_scenic"],
        top_k=10,
        min_score=0.2
    )
    
    knowledge_context = ""
    if search_response.code == 0 and search_response.chunks:
        knowledge_parts: List[str] = []
        for chunk in search_response.chunks:
            if chunk.content:
                knowledge_parts.append(chunk.content)
        knowledge_context = "\n\n".join(knowledge_parts)
    
    if not knowledge_context:
        knowledge_context = """
桐庐主要景点分布：
- 瑶琳镇：瑶琳仙境、红灯笼外婆家
- 县城周边：大奇山、桐君山
- 富春江沿线：严子陵钓台、富春江小三峡
- 东南部：白云源、深澳古村
"""
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        area=state.area,
        scenic_type=state.scenic_type or "全部",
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
        temperature=llm_config.get("temperature", 0.7),
        max_completion_tokens=llm_config.get("max_completion_tokens", 1000)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 从LLM响应中解析景点信息
    scenic_spots: List[Dict[str, Any]] = []
    lines = response_text.split("\n")
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 尝试解析景点信息（格式：景点名称 - 位置 - 类型）
        if "：" in line or "-" in line or "·" in line:
            # 提取景点名称
            spot_info: Dict[str, Any] = {}
            
            # 简单的解析逻辑
            if "：" in line:
                parts = line.split("：")
                if len(parts) >= 1:
                    spot_info["name"] = parts[0].strip().replace("景点", "").strip()
                    spot_info["location"] = parts[1].strip() if len(parts) > 1 else "桐庐县"
            elif "-" in line:
                parts = line.split("-")
                if len(parts) >= 1:
                    spot_info["name"] = parts[0].strip()
                    spot_info["location"] = parts[1].strip() if len(parts) > 1 else "桐庐县"
            elif "·" in line:
                parts = line.split("·")
                if len(parts) >= 1:
                    spot_info["name"] = parts[0].strip()
                    spot_info["location"] = parts[1].strip() if len(parts) > 1 else "桐庐县"
            
            if spot_info.get("name"):
                spot_info["type"] = state.scenic_type or "景点"
                spot_info["distance"] = "请参考具体位置"
                scenic_spots.append(spot_info)
    
    # 如果没有解析出景点，从知识库提取
    if not scenic_spots and search_response.code == 0 and search_response.chunks:
        for chunk in search_response.chunks[:6]:
            if chunk.content:
                # 简单提取景点名称
                content_lines = chunk.content.split("\n")
                for content_line in content_lines:
                    content_line = content_line.strip()
                    if content_line and len(content_line) < 50:
                        scenic_spots.append({
                            "name": content_line,
                            "location": "桐庐县",
                            "type": state.scenic_type or "景点",
                            "distance": "请参考具体位置"
                        })
                        break
    
    # 如果仍然没有景点，使用默认值
    if not scenic_spots:
        scenic_spots = [
            {
                "name": "瑶琳仙境",
                "location": "桐庐县瑶琳镇",
                "type": "溶洞景观",
                "distance": "县城西南约20公里"
            },
            {
                "name": "大奇山国家森林公园",
                "location": "桐庐县城南",
                "type": "自然风光",
                "distance": "县城约5公里"
            }
        ]
    
    # 使用LLM响应作为地图描述
    map_description = response_text if response_text else f"桐庐县{state.area}共有{len(scenic_spots)}个主要景点，分布在县城周边和富春江沿线。"
    
    # 从LLM响应中提取路线建议
    route_suggestion = "建议根据景点位置合理安排行程，避免走回头路。"
    if "路线" in response_text or "建议" in response_text:
        # 尝试提取路线建议部分
        suggestion_lines: List[str] = []
        in_suggestion = False
        for line in lines:
            if "路线" in line or "建议" in line:
                in_suggestion = True
            if in_suggestion:
                suggestion_lines.append(line)
        
        if suggestion_lines:
            route_suggestion = " ".join(suggestion_lines)
    
    return ScenicMapOutput(
        scenic_spots=scenic_spots,
        map_description=map_description,
        route_suggestion=route_suggestion
    )
