"""
打卡排名节点
景点打卡、排行榜、成就系统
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
from graphs.state import CheckinRankingInput, CheckinRankingOutput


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


def checkin_ranking_node(
    state: CheckinRankingInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> CheckinRankingOutput:
    """
    title: 打卡排名
    desc: 景点打卡、排行榜、成就系统
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/checkin_ranking_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索景点信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    
    if state.scenic_spot:
        search_response = knowledge_client.search(
            query=f"{state.scenic_spot} 景点介绍 打卡",
            top_k=2,
            min_score=0.2
        )
        
        knowledge_context = ""
        if search_response.code == 0 and search_response.chunks:
            knowledge_parts: List[str] = []
            for chunk in search_response.chunks:
                if chunk.content:
                    knowledge_parts.append(chunk.content)
            knowledge_context = "\n\n".join(knowledge_parts)
    else:
        knowledge_context = "桐庐主要打卡景点：瑶琳仙境、大奇山、严子陵钓台、富春江小三峡"
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        user_id=state.user_id,
        scenic_spot=state.scenic_spot,
        action=state.action,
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
    
    # 使用LLM返回的结果
    checkin_result = response_text
    ranking_info: Dict[str, Any] = {}
    achievements: List[str] = []
    points = 0
    
    # 从LLM响应中解析信息
    lines = response_text.split("\n")
    for line in lines:
        line = line.strip()
        if "积分" in line:
            # 尝试提取积分
            import re
            match = re.search(r'(\d+)', line)
            if match:
                points = int(match.group(1))
        elif "排名" in line:
            ranking_info["rank"] = line
        elif "成就" in line or "达人" in line:
            achievements.append(line)
    
    # 如果没有提取到成就，从响应中提取前几个词作为成就
    if not achievements and len(lines) > 2:
        achievements = [line for line in lines[:3] if line and len(line) < 20]
    
    # 如果LLM没有返回有效结果，根据操作类型提供默认回复
    if not checkin_result or len(checkin_result) < 10:
        if state.action == "checkin":
            checkin_result = f"打卡成功！{state.scenic_spot}已记录在您的游览足迹中。"
            points = 10
        elif state.action == "ranking":
            checkin_result = "排行榜数据加载中..."
            ranking_info = {"message": "暂无排名数据"}
        elif state.action == "achievements":
            checkin_result = "您的成就：桐庐探索者"
            achievements = ["桐庐探索者"]
    
    return CheckinRankingOutput(
        checkin_result=checkin_result,
        ranking_info=ranking_info,
        achievements=achievements,
        points=points
    )
