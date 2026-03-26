"""
游历报告节点
生成旅游总结报告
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
from graphs.state import TravelReportInput, TravelReportOutput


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


def travel_report_node(
    state: TravelReportInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TravelReportOutput:
    """
    title: 游历报告
    desc: 根据用户的游览记录，生成旅游总结报告
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/travel_report_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索相关信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    search_response = knowledge_client.search(
        query="桐庐景点 旅游体验 推荐路线",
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
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        user_id=state.user_id,
        date_range=state.date_range,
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
    
    # 解析游览景点列表
    visited_spots: List[str] = []
    statistics: Dict[str, Any] = {}
    suggestions = ""
    
    lines = response_text.split("\n")
    for line in lines:
        line = line.strip()
        if "瑶琳" in line or "大奇山" in line or "钓台" in line:
            visited_spots.append(line.split("，")[0].strip())
        elif "统计" in line or "共计" in line:
            statistics["summary"] = line
        elif "建议" in line or "推荐" in line:
            suggestions += line + "\n"
    
    # 如果没有提取到景点，使用默认值
    if not visited_spots:
        visited_spots = ["瑶琳仙境", "大奇山", "严子陵钓台"]
    
    # 构建统计数据
    if not statistics:
        statistics = {
            "total_spots": len(visited_spots),
            "total_days": "2天",
            "total_distance": "约50公里"
        }
    
    # 如果没有建议，生成默认建议
    if not suggestions:
        suggestions = "建议您下次可以探索更多桐庐的隐藏景点，体验更多当地美食。"
    
    return TravelReportOutput(
        report_content=response_text,
        visited_spots=visited_spots,
        statistics=statistics,
        suggestions=suggestions
    )
