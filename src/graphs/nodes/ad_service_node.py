"""
广告服务节点 - 提供精准广告投放服务
"""
import os
import json
from typing import Dict, Any, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage
from graphs.state import AdServiceInput, AdServiceOutput


def ad_service_node(state: AdServiceInput, config: RunnableConfig, runtime: Runtime[Context]) -> AdServiceOutput:
    """
    title: 广告服务
    desc: 根据用户画像和位置信息，提供精准广告投放，计算广告收益
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/ad_service_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        user_id=state.user_id,
        ad_position=state.ad_position,
        user_profile=json.dumps(state.user_profile, ensure_ascii=False),
        location=state.location
    )
    
    # 调用大模型生成广告推荐
    client = LLMClient(ctx=ctx)
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.5)
    )
    
    # 解析响应
    content = response.content
    if isinstance(content, list):
        content = " ".join([item.get("text", "") for item in content if isinstance(item, dict) and item.get("type") == "text"])
    
    try:
        ad_data = json.loads(content)
    except json.JSONDecodeError:
        # 默认广告数据
        ad_data = {
            "ads": [
                {
                    "id": "AD001",
                    "title": "瑶琳仙境门票特惠",
                    "description": "限时特惠，立减20元",
                    "image": "https://example.com/ad1.jpg",
                    "click_url": "https://tonglu.com/promo/ad001"
                }
            ],
            "ad_type": "banner",
            "click_url": "https://tonglu.com/promo",
            "revenue": 0.5  # 每次展示收益（元）
        }
    
    return AdServiceOutput(
        ads=ad_data.get("ads", []),
        ad_type=ad_data.get("ad_type", ""),
        click_url=ad_data.get("click_url", ""),
        revenue=ad_data.get("revenue", 0.0)
    )
