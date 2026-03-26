"""
意图识别节点
识别用户的意图，决定后续处理流程
"""
import os
import json
from typing import Dict, Any, Union, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import IntentRecognitionInput, IntentRecognitionOutput
from utils.file.file import File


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


def intent_recognition_node(
    state: IntentRecognitionInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> IntentRecognitionOutput:
    """
    title: 意图识别
    desc: 分析用户输入和上传内容，识别用户意图（景点识别、天气查询、美食推荐、酒店推荐等）
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/intent_recognition_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 构建消息
    messages = []
    
    # 系统提示词
    messages.append(SystemMessage(content=sp))
    
    # 用户消息
    user_message_content: List[Dict[str, Any]] = []
    user_message_content.append({
        "type": "text",
        "text": up.replace("{{user_input}}", state.user_input or "请识别我的意图")
    })
    
    # 如果有图片，添加到消息中
    if state.user_image and isinstance(state.user_image, File):
        user_message_content.append({
            "type": "text",
            "text": "用户还上传了一张图片。"
        })
        user_message_content.append({
            "type": "image_url",
            "image_url": {
                "url": state.user_image.url
            }
        })
    
    messages.append(HumanMessage(content=user_message_content))
    
    # 调用大模型
    client = LLMClient(ctx=ctx)
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.3),
        max_completion_tokens=llm_config.get("max_completion_tokens", 1000)
    )
    
    # 解析结果
    response_text = get_text_content(response.content).strip()
    
    # 提取意图和置信度
    intent = "other"
    confidence = 0.5
    
    # 简单的意图提取逻辑
    if "scenic_recognition" in response_text.lower():
        intent = "scenic_recognition"
        confidence = 0.9
    elif "trip_planning" in response_text.lower():
        intent = "trip_planning"
        confidence = 0.9
    elif "ai_companion" in response_text.lower():
        intent = "ai_companion"
        confidence = 0.9
    elif "scenic_map" in response_text.lower():
        intent = "scenic_map"
        confidence = 0.9
    elif "find_restroom" in response_text.lower():
        intent = "find_restroom"
        confidence = 0.9
    elif "map_navigation" in response_text.lower():
        intent = "map_navigation"
        confidence = 0.9
    elif "travel_guide" in response_text.lower():
        intent = "travel_guide"
        confidence = 0.9
    elif "translation" in response_text.lower():
        intent = "translation"
        confidence = 0.9
    elif "travel_diary" in response_text.lower():
        intent = "travel_diary"
        confidence = 0.9
    elif "ai_video" in response_text.lower():
        intent = "ai_video"
        confidence = 0.9
    elif "travel_report" in response_text.lower():
        intent = "travel_report"
        confidence = 0.9
    elif "checkin_ranking" in response_text.lower():
        intent = "checkin_ranking"
        confidence = 0.9
    elif "lucky_draw" in response_text.lower():
        intent = "lucky_draw"
        confidence = 0.9
    elif "festival_event" in response_text.lower():
        intent = "festival_event"
        confidence = 0.9
    elif "feedback" in response_text.lower():
        intent = "feedback"
        confidence = 0.9
    elif "weather" in response_text.lower():
        intent = "weather"
        confidence = 0.9
    elif "restaurant" in response_text.lower():
        intent = "restaurant"
        confidence = 0.9
    elif "hotel" in response_text.lower():
        intent = "hotel"
        confidence = 0.9
    elif "ticket" in response_text.lower():
        intent = "ticket"
        confidence = 0.9
    
    # 如果有图片，倾向于景点识别
    if state.user_image:
        intent = "scenic_recognition"
        confidence = 0.95
    
    return IntentRecognitionOutput(
        intent=intent,
        confidence=confidence
    )
