"""
智能购票节点
查询桐庐景点门票信息，提供购票方式
"""
import os
import json
import re
from typing import Dict, Any, List, Union
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient, KnowledgeClient, SearchClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import TicketServiceInput, TicketServiceOutput


def get_text_content(content: Union[str, List[Union[str, Dict[str, Any]]]]) -> str:
    """
    安全地从AIMessage.content中提取文本内容
    """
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


def extract_scenic_spot(text: str) -> str:
    """
    从用户输入中提取景点名称
    """
    # 常见的桐庐景点关键词
    scenic_keywords = [
        "瑶琳仙境", "大奇山", "严子陵钓台", "富春江", "白云源", 
        "深澳古村", "芦茨湾", "红灯笼", "天子地", "垂云通天河",
        "天目溪漂流", "浪石金滩", "桐君山"
    ]
    
    for keyword in scenic_keywords:
        if keyword in text:
            return keyword
    
    return ""


def ticket_service_node(
    state: TicketServiceInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TicketServiceOutput:
    """
    title: 智能购票
    desc: 查询桐庐景点门票信息，提供票价、购票链接和优惠信息
    integrations: 大语言模型, 知识库, Web搜索
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/ticket_service_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 提取景点名称
    scenic_spot = state.scenic_spot
    if not scenic_spot:
        scenic_spot = extract_scenic_spot(state.user_input)
    
    if not scenic_spot:
        scenic_spot = "桐庐景区"  # 默认
    
    # 1. 从知识库检索门票信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    search_response = knowledge_client.search(
        query=f"{scenic_spot} 门票 价格 购票",
        table_names=["tonglu_scenic"],
        top_k=3,
        min_score=0.2
    )
    
    knowledge_context = ""
    if search_response.code == 0 and search_response.chunks:
        knowledge_parts: List[str] = []
        for chunk in search_response.chunks:
            if chunk.content:
                knowledge_parts.append(chunk.content)
        knowledge_context = "\n\n".join(knowledge_parts)
    
    # 2. 使用Web搜索获取实时票价信息
    search_client = SearchClient(ctx=ctx)
    web_response = search_client.web_search(
        query=f"{scenic_spot}门票价格 购票优惠 2024",
        count=3
    )
    
    web_context = ""
    if web_response.web_items:
        web_parts: List[str] = []
        for item in web_response.web_items:
            if item.snippet:
                web_parts.append(item.snippet)
        web_context = "\n".join(web_parts)
    
    # 合并信息
    combined_context = ""
    if knowledge_context:
        combined_context += "知识库信息：\n" + knowledge_context + "\n\n"
    if web_context:
        combined_context += "实时信息：\n" + web_context
    
    if not combined_context:
        combined_context = f"{scenic_spot}是桐庐著名景点，建议通过官方渠道或旅游平台购票。"
    
    # 使用Jinja2渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        scenic_spot=scenic_spot,
        context=combined_context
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
        temperature=llm_config.get("temperature", 0.3),
        max_completion_tokens=llm_config.get("max_completion_tokens", 800)
    )
    
    # 解析结果
    response_text = get_text_content(response.content).strip()
    
    # 提取关键信息
    ticket_info: Dict[str, Any] = {
        "scenic_spot": scenic_spot,
        "full_text": response_text
    }
    
    # 提取价格
    price_match = re.search(r'(\d+[-~]\d+元|\d+元)', response_text)
    price = price_match.group(1) if price_match else "请咨询景区"
    
    # 提取购票方式
    purchase_url = ""
    if "官方网站" in response_text or "官方" in response_text:
        purchase_url = "建议通过景区官方网站或小程序购票"
    elif "携程" in response_text or "美团" in response_text or "飞猪" in response_text:
        purchase_url = "可通过携程、美团、飞猪等平台购票"
    
    # 提取优惠信息
    discount_info = ""
    if "优惠" in response_text or "折扣" in response_text:
        discount_lines = [line for line in response_text.split('\n') if '优惠' in line or '折扣' in line]
        if discount_lines:
            discount_info = discount_lines[0].strip()
    
    # 购票提示
    tips = "建议提前在线购票，可享受优惠；节假日请提前预订；注意查看退改政策。"
    
    return TicketServiceOutput(
        scenic_spot=scenic_spot,
        ticket_info=ticket_info,
        price=price,
        purchase_url=purchase_url,
        discount_info=discount_info,
        tips=tips
    )
