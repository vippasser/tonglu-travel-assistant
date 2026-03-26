"""
游客反馈节点
用户意见收集和反馈
"""
import os
import json
import uuid
from typing import Dict, Any, List, Union
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import FeedbackInput, FeedbackOutput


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


def feedback_node(
    state: FeedbackInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FeedbackOutput:
    """
    title: 游客反馈
    desc: 收集用户意见和建议，提升服务质量
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/feedback_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 生成反馈ID
    feedback_id = f"FB{uuid.uuid4().hex[:8].upper()}"
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        feedback_type=state.feedback_type,
        feedback_content=state.feedback_content,
        scenic_spot=state.scenic_spot
    )
    
    # 构建消息
    messages = []
    messages.append(SystemMessage(content=sp))
    messages.append(HumanMessage(content=user_prompt))
    
    # 调用大模型生成回复
    client = LLMClient(ctx=ctx)
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.7),
        max_completion_tokens=llm_config.get("max_completion_tokens", 500)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 根据反馈类型生成不同的回复
    if state.feedback_type == "suggestion":
        response_text = f"感谢您的宝贵建议！{response_text}"
    elif state.feedback_type == "complaint":
        response_text = f"非常抱歉给您带来不好的体验，我们会尽快处理。{response_text}"
    elif state.feedback_type == "praise":
        response_text = f"感谢您的认可和鼓励！{response_text}"
    
    # 感谢语
    thanks_message = "感谢您对桐庐旅游的支持与关注，我们将持续为您提供更好的服务！"
    
    return FeedbackOutput(
        feedback_id=feedback_id,
        response=response_text,
        status="已收到，正在处理中",
        thanks_message=thanks_message
    )
