"""
购票支付节点 - 支持收钱吧支付（个人可用）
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
from tools.shouqianba_payment import create_payment_order, query_payment_order


# 门票价格配置（可以从知识库获取）
TICKET_PRICES = {
    "瑶琳仙境": {"adult": 116, "student": 58, "senior": 58, "description": "溶洞奇观"},
    "垂云通天河": {"adult": 108, "student": 54, "senior": 54, "description": "地下暗河"},
    "大奇山国家森林公园": {"adult": 65, "student": 32, "senior": 32, "description": "森林氧吧"},
    "桐庐天子地风景区": {"adult": 99, "student": 50, "senior": 50, "description": "山水风光"},
    "严子陵钓台": {"adult": 60, "student": 30, "senior": 30, "description": "富春江畔"},
    "白云源": {"adult": 55, "student": 28, "senior": 28, "description": "瀑布溪流"}
}

# 会员折扣配置
MEMBERSHIP_DISCOUNTS = {
    "normal": 1.0,      # 普通用户无折扣
    "monthly": 0.95,    # 月度会员95折
    "yearly": 0.9,      # 年度会员9折
    "lifetime": 0.85    # 终身会员85折
}

# 票种名称映射
TICKET_TYPE_NAMES = {
    "adult": "成人票",
    "student": "学生票",
    "senior": "老年票",
    "child": "儿童票"
}


def ticket_payment_node(state: TicketPaymentInput, config: RunnableConfig, runtime: Runtime[Context]) -> TicketPaymentOutput:
    """
    title: 购票支付
    desc: 处理景点门票购买，支持收钱吧支付（微信/支付宝），个人商户可用
    integrations: 大语言模型, 收钱吧支付
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/ticket_payment_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 获取参数
    scenic_spot = state.scenic_spot
    ticket_type = state.ticket_type or "adult"
    quantity = state.quantity or 1
    payment_method = state.payment_method or "wechat"
    user_level = state.user_level or "normal"
    
    # 获取门票价格信息
    spot_info = TICKET_PRICES.get(scenic_spot, {"adult": 100, "student": 50, "senior": 50, "description": "景点门票"})
    unit_price = spot_info.get(ticket_type, 100)
    
    # 计算金额
    total_amount = unit_price * quantity
    
    # 应用会员折扣
    discount_rate = MEMBERSHIP_DISCOUNTS.get(user_level, 1.0)
    final_amount = round(total_amount * discount_rate, 2)
    
    # 生成订单号
    order_id = f"TL{int(time.time())}{uuid.uuid4().hex[:8].upper()}"
    
    # 票种名称
    ticket_type_name = TICKET_TYPE_NAMES.get(ticket_type, "门票")
    
    # 构建订单标题
    order_title = f"{scenic_spot}{ticket_type_name}x{quantity}"
    
    # 调用收钱吧支付创建订单
    payment_result = create_payment_order(
        amount=final_amount,
        title=order_title,
        order_id=order_id,
        pay_type=payment_method,
        description=f"桐庐旅游-{scenic_spot}门票"
    )
    
    # 生成支付提示信息
    if payment_result.get("success"):
        payment_url = payment_result.get("pay_url", "")
        qr_code = payment_result.get("qr_code", "")
        deep_link = payment_result.get("deep_link", "")
        
        # 调用大模型生成购票提示
        up_tpl = Template(up)
        user_prompt = up_tpl.render(
            scenic_spot=scenic_spot,
            ticket_type=ticket_type_name,
            quantity=quantity,
            unit_price=unit_price,
            total_amount=total_amount,
            discount_amount=round(total_amount - final_amount, 2),
            final_amount=final_amount,
            payment_method="微信支付" if payment_method == "wechat" else "支付宝"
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
            deep_link=deep_link,  # 小程序可直接跳转的链接
            amount=final_amount,
            discount_applied=f"会员优惠{round((1-discount_rate)*100)}%" if discount_rate < 1 else "无折扣",
            status="pending",
            message=content,
            expire_time=payment_result.get("expire_time", "")
        )
    
    else:
        # 支付创建失败或演示模式
        error_msg = payment_result.get("error", "创建支付订单失败")
        demo_mode = payment_result.get("demo_mode", False)
        
        if demo_mode:
            # 演示模式：返回模拟支付链接
            demo_payment_url = f"https://demo.tonglu.com/pay/{order_id}"
            demo_qr_code = f"weixin://demo/pay/{order_id}"
            
            return TicketPaymentOutput(
                order_id=order_id,
                payment_url=demo_payment_url,
                qr_code=demo_qr_code,
                deep_link="",
                amount=final_amount,
                discount_applied=f"会员优惠{round((1-discount_rate)*100)}%" if discount_rate < 1 else "无折扣",
                status="demo",
                message=f"【演示模式】{error_msg}。订单已生成，金额：{final_amount}元。请配置收钱吧账号后启用真实支付。",
                expire_time=""
            )
        else:
            return TicketPaymentOutput(
                order_id=order_id,
                payment_url="",
                qr_code="",
                deep_link="",
                amount=final_amount,
                discount_applied="",
                status="failed",
                message=f"支付创建失败：{error_msg}",
                expire_time=""
            )
