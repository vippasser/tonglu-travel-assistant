"""
购票支付节点 - 实现景点门票购买和支付功能
"""
import os
import json
import uuid
import time
from typing import Dict, Any
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage
from graphs.state import TicketPaymentInput, TicketPaymentOutput


def ticket_payment_node(state: TicketPaymentInput, config: RunnableConfig, runtime: Runtime[Context]) -> TicketPaymentOutput:
    """
    title: 购票支付
    desc: 处理景点门票购买，生成支付订单，支持微信/支付宝支付
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/ticket_payment_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 生成订单ID
    order_id = f"TL{int(time.time())}{uuid.uuid4().hex[:8].upper()}"
    
    # 门票价格配置（从配置文件或知识库获取）
    ticket_prices = {
        "瑶琳仙境": {"adult": 116, "student": 58, "senior": 58},
        "垂云通天河": {"adult": 108, "student": 54, "senior": 54},
        "大奇山国家森林公园": {"adult": 65, "student": 32, "senior": 32},
        "桐庐天子地风景区": {"adult": 99, "student": 50, "senior": 50}
    }
    
    # 获取参数
    scenic_spot = state.scenic_spot
    ticket_type = state.ticket_type
    quantity = state.quantity
    
    # 计算金额
    price_info = ticket_prices.get(scenic_spot, {"adult": 100, "student": 50, "senior": 50})
    unit_price = price_info.get(ticket_type, 100)
    total_amount = unit_price * quantity
    
    # 应用会员折扣
    discount = 0.9
    final_amount = round(total_amount * discount, 2)
    
    # 生成支付链接
    payment_url = f"https://pay.tonglu.com/order/{order_id}"
    qr_code = f"weixin://wxpay/bizpayurl?pr={order_id}"
    
    # 调用大模型生成购票提示
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        scenic_spot=scenic_spot,
        ticket_type=ticket_type,
        quantity=quantity,
        total_amount=final_amount,
        payment_method=state.payment_method
    )
    
    client = LLMClient(ctx=ctx)
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt)
    ]
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.3)
    )
    
    content = response.content
    if isinstance(content, list):
        content = " ".join([item.get("text", "") for item in content if isinstance(item, dict) and item.get("type") == "text"])
    
    return TicketPaymentOutput(
        order_id=order_id,
        payment_url=payment_url,
        qr_code=qr_code,
        amount=final_amount,
        discount_applied=f"会员优惠{(1-discount)*100:.0f}%",
        status="pending"
    )
