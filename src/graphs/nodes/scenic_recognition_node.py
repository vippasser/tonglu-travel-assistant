"""
景点识别节点
使用多模态模型识别图片中的景点
"""
import os
import json
from typing import Dict, Any, Union, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import ScenicRecognitionInput, ScenicRecognitionOutput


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


def scenic_recognition_node(
    state: ScenicRecognitionInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> ScenicRecognitionOutput:
    """
    title: 景点识别
    desc: 使用多模态模型识别图片中的桐庐景点，返回景点名称、描述和位置
    integrations: 多模态大模型
    """
    ctx = runtime.context
    
    # 检查是否有图片
    if not state.user_image:
        return ScenicRecognitionOutput(
            scenic_spot_name="未知景点",
            scenic_spot_description="未提供图片，无法识别景点",
            scenic_spot_location="桐庐县"
        )
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/scenic_recognition_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 构建消息
    messages = []
    messages.append(SystemMessage(content=sp))
    
    # 用户消息 - 包含图片
    user_message_content: List[Dict[str, Any]] = [
        {
            "type": "text",
            "text": up
        },
        {
            "type": "image_url",
            "image_url": {
                "url": state.user_image.url
            }
        }
    ]
    
    messages.append(HumanMessage(content=user_message_content))
    
    # 调用多模态模型
    client = LLMClient(ctx=ctx)
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-6-vision-250815"),
        temperature=llm_config.get("temperature", 0.3),
        max_completion_tokens=llm_config.get("max_completion_tokens", 1000)
    )
    
    # 解析结果
    response_text = get_text_content(response.content).strip()
    
    # 从响应中提取景点信息
    # 简单的解析逻辑，实际可以更复杂
    lines = response_text.split("\n")
    scenic_spot_name = "桐庐景点"
    scenic_spot_description = ""
    scenic_spot_location = "桐庐县"
    
    for line in lines:
        line = line.strip()
        if line.startswith("景点名称：") or line.startswith("景点:"):
            scenic_spot_name = line.split("：", 1)[-1].split(":", 1)[-1].strip()
        elif line.startswith("描述：") or line.startswith("简介:"):
            scenic_spot_description = line.split("：", 1)[-1].split(":", 1)[-1].strip()
        elif line.startswith("位置：") or line.startswith("地址:"):
            scenic_spot_location = line.split("：", 1)[-1].split(":", 1)[-1].strip()
    
    # 如果没有提取到，使用整个响应作为描述
    if not scenic_spot_description:
        scenic_spot_description = response_text
    
    return ScenicRecognitionOutput(
        scenic_spot_name=scenic_spot_name,
        scenic_spot_description=scenic_spot_description,
        scenic_spot_location=scenic_spot_location
    )
