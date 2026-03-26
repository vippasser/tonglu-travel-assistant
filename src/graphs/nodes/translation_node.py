"""
翻译助手节点
提供多语言翻译服务，支持中英日韩
"""
import os
import json
from typing import Dict, Any, List, Union
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import TranslationInput, TranslationOutput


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


def translation_node(
    state: TranslationInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> TranslationOutput:
    """
    title: 翻译助手
    desc: 提供中英日韩多语言翻译服务，助力国际游客
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/translation_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 语言映射
    lang_names = {
        "zh": "中文",
        "en": "英语",
        "ja": "日语",
        "ko": "韩语"
    }
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        text=state.text,
        source_lang=lang_names.get(state.source_lang, "中文"),
        target_lang=lang_names.get(state.target_lang, "英语")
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
        max_completion_tokens=llm_config.get("max_completion_tokens", 1000)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 解析翻译结果
    translated_text = response_text
    pronunciation = ""
    usage_tips = ""
    
    lines = response_text.split("\n")
    
    # 尝试提取翻译结果和发音
    for i, line in enumerate(lines):
        line = line.strip()
        
        # 提取翻译结果（通常是第一行或标注为"翻译："的行）
        if i == 0 and not line.startswith("翻译") and not line.startswith("发音"):
            translated_text = line
        elif line.startswith("翻译") and "：" in line:
            translated_text = line.split("：")[1].strip()
        elif line.startswith("发音") and "：" in line:
            pronunciation = line.split("：")[1].strip()
        elif line.startswith("使用") or line.startswith("场景") or line.startswith("提示"):
            usage_tips = line
    
    # 如果没有提取到发音，根据目标语言生成
    if not pronunciation and state.target_lang in ["en", "ja", "ko"]:
        # 简单的发音提示
        pronunciation = f"请参考{lang_names.get(state.target_lang, '目标语言')}发音"
    
    # 生成使用场景提示
    if not usage_tips:
        if state.source_lang == "zh" and state.target_lang == "en":
            usage_tips = "适用于景区问路、购物、用餐等场景"
        elif state.source_lang == "en" and state.target_lang == "zh":
            usage_tips = "帮助外国游客理解中文标识和服务"
        else:
            usage_tips = "适用于国际游客交流场景"
    
    return TranslationOutput(
        translated_text=translated_text,
        source_lang=state.source_lang,
        target_lang=state.target_lang,
        pronunciation=pronunciation,
        usage_tips=usage_tips
    )
