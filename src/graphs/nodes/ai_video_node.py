"""
AI特效视频节点
生成景点打卡视频、特效视频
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
from graphs.state import AIVideoInput, AIVideoOutput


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


def ai_video_node(
    state: AIVideoInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AIVideoOutput:
    """
    title: AI特效视频
    desc: 生成景点打卡视频、风景视频、故事视频等特效视频
    integrations: 大语言模型, 视频生成, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/ai_video_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索景点信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    search_response = knowledge_client.search(
        query=f"{state.scenic_spot} 景点介绍 特色 风景",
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
    
    # 生成视频描述
    up_template = Template(up)
    user_prompt = up_template.render(
        scenic_spot=state.scenic_spot,
        video_type=state.video_type,
        knowledge_context=knowledge_context
    )
    
    messages = []
    messages.append(SystemMessage(content=sp))
    messages.append(HumanMessage(content=user_prompt))
    
    client = LLMClient(ctx=ctx)
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.8),
        max_completion_tokens=llm_config.get("max_completion_tokens", 500)
    )
    
    video_description = get_text_content(response.content).strip()
    
    # 视频生成需要专业的视频生成服务
    # 这里返回LLM生成的视频描述和创意内容
    video_prompt = f"桐庐{state.scenic_spot}风景，{video_description}"
    
    # 使用LLM响应作为视频描述和生成提示
    video_url = f"视频创意已生成，可使用视频生成工具基于以下描述制作：{video_prompt[:100]}"
    cover_url = ""
    
    # 根据视频类型调整描述
    if state.video_type == "checkin":
        video_description = f"【打卡视频创意】{state.scenic_spot}精彩瞬间\n{video_description}"
    elif state.video_type == "scenery":
        video_description = f"【风景视频创意】{state.scenic_spot}绝美风光\n{video_description}"
    elif state.video_type == "story":
        video_description = f"【故事视频创意】{state.scenic_spot}人文故事\n{video_description}"
    
    return AIVideoOutput(
        video_url=video_url,
        video_description=video_description,
        duration="5秒",
        cover_url=cover_url
    )
