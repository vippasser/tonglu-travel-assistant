"""
行程规划节点
根据用户时间和偏好生成桐庐旅游行程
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
from graphs.state import TripPlanningInput, TripPlanningOutput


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


def trip_planning_node(
    state: TripPlanningInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TripPlanningOutput:
    """
    title: 行程规划
    desc: 根据用户时间和偏好，智能规划桐庐旅游行程
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/trip_planning_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索景点信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    search_response = knowledge_client.search(
        query="桐庐景点推荐 旅游路线 行程安排",
        table_names=["tonglu_scenic"],
        top_k=5,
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
桐庐主要景点：
1. 瑶琳仙境 - 著名溶洞景观
2. 大奇山国家森林公园 - 自然风光
3. 严子陵钓台 - 历史文化
4. 富春江小三峡 - 江景风光
5. 白云源 - 原生态景区
6. 深澳古村 - 古村落文化
"""
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        duration=state.duration,
        preferences=state.preferences or "不限",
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
        max_completion_tokens=llm_config.get("max_completion_tokens", 2000)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 解析行程安排
    itinerary: List[Dict[str, Any]] = []
    lines = response_text.split("\n")
    current_day: Dict[str, Any] = {}
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # 检测是否是新的一天
        if "第" in line and "天" in line or "Day" in line.lower():
            if current_day and current_day.get("day"):
                itinerary.append(current_day)
            current_day = {"day": line, "spots": [], "description": ""}
        elif current_day and ("点" in line or line.startswith("上午") or line.startswith("下午")):
            current_day["spots"].append(line)
        elif current_day and not current_day.get("description"):
            current_day["description"] = line
    
    if current_day and current_day.get("day"):
        itinerary.append(current_day)
    
    # 如果没有解析出结构化数据，创建默认行程
    if not itinerary:
        itinerary = [
            {
                "day": "第1天",
                "spots": ["瑶琳仙境", "红灯笼外婆家"],
                "description": "探索桐庐著名溶洞景观，体验乡村风情"
            }
        ]
    
    # 生成概述
    summary = f"为您规划{state.duration}的桐庐之旅，精选最值得游玩的景点。"
    
    # 行程建议
    tips = "建议提前预订门票，注意景区开放时间，合理安排行程避免过于紧凑。"
    
    return TripPlanningOutput(
        itinerary=itinerary,
        summary=summary,
        tips=tips
    )
