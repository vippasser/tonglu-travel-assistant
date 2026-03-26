"""
祈福抽签节点
趣味互动功能，抽签祈福
"""
import os
import json
import random
from typing import Dict, Any, List, Union
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import LuckyDrawInput, LuckyDrawOutput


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


def lucky_draw_node(
    state: LuckyDrawInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> LuckyDrawOutput:
    """
    title: 祈福抽签
    desc: 趣味互动功能，提供抽签、祈福、许愿服务
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/lucky_draw_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 预定义的签文和祝福语
    fortune_results = [
        ("上上签", "福星高照，万事如意"),
        ("上签", "好运连连，心想事成"),
        ("中上签", "平稳顺遂，稳步前进"),
        ("中签", "守得云开见月明"),
        ("中下签", "谨慎行事，待时而动"),
        ("下签", "否极泰来，转机将至")
    ]
    
    lucky_items = [
        "幸运颜色：红色",
        "幸运数字：8",
        "幸运方位：东南",
        "幸运美食：桐庐三宝",
        "幸运景点：瑶琳仙境"
    ]
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        draw_type=state.draw_type,
        scenic_spot=state.scenic_spot
    )
    
    # 构建消息
    messages = []
    messages.append(SystemMessage(content=sp))
    messages.append(HumanMessage(content=user_prompt))
    
    # 调用大模型生成个性化祝福
    client = LLMClient(ctx=ctx)
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.9),
        max_completion_tokens=llm_config.get("max_completion_tokens", 500)
    )
    
    blessing_text = get_text_content(response.content).strip()
    
    # 随机抽取签文
    draw_result, result_desc = random.choice(fortune_results)
    lucky_item = random.choice(lucky_items)
    
    # 根据抽签类型调整结果
    if state.draw_type == "fortune":
        draw_result = f"您抽到了【{draw_result}】\n{result_desc}"
    elif state.draw_type == "blessing":
        draw_result = f"桐庐{state.scenic_spot}为您祈福\n{blessing_text}"
    elif state.draw_type == "wish":
        draw_result = f"许愿成功！\n{blessing_text}"
    
    # 温馨提示
    tips = "签文仅供娱乐，愿您在桐庐度过美好时光！"
    
    return LuckyDrawOutput(
        draw_result=draw_result,
        blessing_text=blessing_text,
        lucky_item=lucky_item,
        tips=tips
    )
