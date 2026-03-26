"""
景点故事生成节点
从知识库检索景点信息，生成有趣的故事
"""
import os
import json
from typing import Dict, Any, Union, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient, KnowledgeClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import StoryGenerationInput, StoryGenerationOutput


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


def story_generation_node(
    state: StoryGenerationInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> StoryGenerationOutput:
    """
    title: 景点故事生成
    desc: 从知识库检索景点信息，用轻松有趣的语言生成景点故事，不啰嗦
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/story_generation_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索景点信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    
    # 搜索景点相关信息
    search_query = f"{state.scenic_spot_name} 桐庐 景点介绍 历史故事"
    search_response = knowledge_client.search(
        query=search_query,
        top_k=3,
        min_score=0.3
    )
    
    # 提取知识库内容
    knowledge_context = ""
    if search_response.code == 0 and search_response.chunks:
        knowledge_parts: List[str] = []
        for chunk in search_response.chunks:
            if chunk.content:
                knowledge_parts.append(chunk.content)
        knowledge_context = "\n\n".join(knowledge_parts)
    
    # 如果知识库没有内容，使用景点描述
    if not knowledge_context:
        knowledge_context = state.scenic_spot_description or f"{state.scenic_spot_name}是桐庐著名的旅游景点。"
    
    # 使用Jinja2渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        scenic_spot_name=state.scenic_spot_name,
        scenic_spot_description=state.scenic_spot_description,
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
    
    # 解析结果
    story = get_text_content(response.content).strip()
    
    return StoryGenerationOutput(
        spot_story=story
    )
