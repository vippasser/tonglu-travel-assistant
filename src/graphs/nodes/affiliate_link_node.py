"""
推广链接节点 - 生成推广链接，计算佣金
"""
import os
import json
import hashlib
import base64
from typing import Dict, Any
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage
from graphs.state import AffiliateLinkInput, AffiliateLinkOutput


def affiliate_link_node(state: AffiliateLinkInput, config: RunnableConfig, runtime: Runtime[Context]) -> AffiliateLinkOutput:
    """
    title: 推广链接生成
    desc: 生成商品推广链接，计算预计佣金，支持多平台分享
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/affiliate_link_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 生成推广码
    affiliate_code = hashlib.md5(f"{state.user_id}{state.product_id}{state.platform}".encode()).hexdigest()[:8].upper()
    
    # 生成推广链接
    base_url = "https://tonglu.com/p"
    affiliate_link = f"{base_url}/{state.product_id}?ref={affiliate_code}"
    short_link = f"https://t.cn/{affiliate_code}"
    qr_code = f"https://qr.tonglu.com/{affiliate_code}"
    
    # 获取商品价格（从商品服务或配置获取）
    # 根据商品ID查询价格，这里使用基础价格
    base_prices = {
        "TL001": 168,
        "TL002": 99,
        "TL003": 258,
        "TL004": 88
    }
    product_price = float(base_prices.get(state.product_id, 100))
    commission_amount = round(product_price * state.commission_rate, 2)
    
    # 调用大模型生成分享文案
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        user_id=state.user_id,
        product_id=state.product_id,
        platform=state.platform,
        commission_rate=state.commission_rate,
        commission_amount=commission_amount
    )
    
    client = LLMClient(ctx=ctx)
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.7)
    )
    
    content = response.content
    if isinstance(content, list):
        content = " ".join([item.get("text", "") for item in content if isinstance(item, dict) and item.get("type") == "text"])
    
    # 提取分享文案
    share_text = content if content else f"🎉 发现好物！桐庐特产推荐，点击购买支持我！{short_link}"
    
    return AffiliateLinkOutput(
        affiliate_link=affiliate_link,
        short_link=short_link,
        qr_code=qr_code,
        commission_amount=commission_amount,
        share_text=share_text
    )
