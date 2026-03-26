"""
AI伴游节点
实时语音陪伴导览，像真人导游一样
"""
import os
import json
from typing import Dict, Any, List, Union
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient, TTSClient, KnowledgeClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import AICompanionInput, AICompanionOutput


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


def ai_companion_node(
    state: AICompanionInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AICompanionOutput:
    """
    title: AI伴游
    desc: 像真人导游一样陪伴游客，提供实时语音导览和问答
    integrations: 大语言模型, 语音合成, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/ai_companion_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索相关信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    search_query = f"{state.current_location} {state.user_question} 桐庐旅游"
    search_response = knowledge_client.search(
        query=search_query,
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
        user_question=state.user_question or "介绍一下桐庐",
        current_location=state.current_location or "桐庐",
        knowledge_context=knowledge_context or "桐庐是浙江省杭州市下辖县，以山水风光著称"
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
        max_completion_tokens=llm_config.get("max_completion_tokens", 500)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 生成语音回复
    tts_client = TTSClient(ctx=ctx)
    audio_url, _ = tts_client.synthesize(
        uid="tonglu_companion",
        text=response_text,
        speaker="zh_female_vv_uranus_bigtts",
        speech_rate=10
    )
    
    # 生成推荐内容
    suggestions: List[str] = []
    if "瑶琳仙境" in response_text:
        suggestions.append("瑶琳仙境 - 神奇的溶洞世界")
    if "大奇山" in response_text:
        suggestions.append("大奇山 - 登山赏景好去处")
    if "富春江" in response_text:
        suggestions.append("富春江 - 乘船游江，诗画山水")
    
    if not suggestions:
        suggestions = ["瑶琳仙境", "大奇山国家森林公园", "严子陵钓台"]
    
    return AICompanionOutput(
        response=response_text,
        suggestions=suggestions,
        audio_url=audio_url
    )
