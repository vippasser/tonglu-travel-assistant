"""
节日活动节点
节假日特殊活动推送
"""
import os
import json
from datetime import datetime
from typing import Dict, Any, List, Union
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient, KnowledgeClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import FestivalEventInput, FestivalEventOutput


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


def festival_event_node(
    state: FestivalEventInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FestivalEventOutput:
    """
    title: 节日活动
    desc: 节假日特殊活动推送，提供活动信息和优惠
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/festival_event_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索活动信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    search_response = knowledge_client.search(
        query=f"{state.festival} 活动 优惠 桐庐",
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
    
    # 当前时间
    current_date = datetime.now().strftime("%Y年%m月%d日")
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        festival=state.festival,
        action=state.action,
        current_date=current_date,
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
        max_completion_tokens=llm_config.get("max_completion_tokens", 1500)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 解析活动信息
    activities: List[Dict[str, Any]] = []
    discounts: List[str] = []
    time_range = ""
    
    lines = response_text.split("\n")
    for line in lines:
        line = line.strip()
        if "活动" in line or "演出" in line or "表演" in line:
            activities.append({
                "name": line,
                "description": "",
                "time": ""
            })
        elif "优惠" in line or "折扣" in line:
            discounts.append(line)
        elif "时间" in line or "日期" in line:
            time_range = line
    
    # 如果没有提取到活动，生成默认活动
    if not activities:
        activities = [
            {
                "name": f"{state.festival}特色活动",
                "description": "精彩纷呈的节日庆典",
                "time": "全天"
            }
        ]
    
    # 如果没有优惠信息
    if not discounts:
        discounts = ["门票9折优惠", "餐饮满100减20"]
    
    # 如果没有时间范围
    if not time_range:
        time_range = f"{current_date}起"
    
    return FestivalEventOutput(
        event_info=response_text,
        activities=activities[:5],
        discounts=discounts[:5],
        time_range=time_range
    )
