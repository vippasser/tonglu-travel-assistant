"""
游记文案生成节点
AI帮用户生成朋友圈、小红书、抖音等平台的游记文案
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
from graphs.state import TravelDiaryInput, TravelDiaryOutput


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


def travel_diary_node(
    state: TravelDiaryInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TravelDiaryOutput:
    """
    title: 游记文案生成
    desc: AI帮用户生成朋友圈、小红书、抖音等平台的游记文案
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/travel_diary_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索景点信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    search_response = knowledge_client.search(
        query=f"{state.scenic_spot} 景点介绍 特色 亮点",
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
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        scenic_spot=state.scenic_spot,
        style=state.style,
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
        temperature=llm_config.get("temperature", 0.9),
        max_completion_tokens=llm_config.get("max_completion_tokens", 1500)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 解析文案内容
    title = ""
    tags: List[str] = []
    emojis = ""
    
    lines = response_text.split("\n")
    for line in lines:
        line = line.strip()
        if line.startswith("标题") or line.startswith("【"):
            title = line.replace("标题：", "").replace("【", "").replace("】", "").strip()
        elif line.startswith("标签") or line.startswith("#"):
            tag_text = line.replace("标签：", "").replace("#", "").strip()
            tags = [tag.strip() for tag in tag_text.split() if tag.strip()]
        elif line.startswith("表情") or line.startswith("emoji"):
            emojis = line.split("：")[-1].strip() if "：" in line else ""
    
    # 如果没有提取到标签，生成默认标签
    if not tags:
        tags = [f"#{state.scenic_spot}", "#桐庐旅游", "#周末去哪儿"]
    
    # 如果没有提取到标题，从第一行提取
    if not title and lines:
        title = lines[0][:30]
    
    # 生成表情符号
    if not emojis:
        emojis = "🌟✨📸"
    
    return TravelDiaryOutput(
        diary_content=response_text,
        title=title,
        tags=tags[:5],
        emojis=emojis
    )
