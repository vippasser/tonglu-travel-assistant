"""
会员服务节点 - 支持收钱吧支付（个人可用）
"""
import os
import json
import uuid
import time
from typing import Dict, Any, List
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage
from graphs.state import MembershipInput, MembershipOutput
from tools.shouqianba_payment import create_payment_order


# 会员等级配置
MEMBERSHIP_PLANS = {
    "monthly": {
        "name": "月度会员",
        "price": 29.9,
        "duration": "1个月",
        "duration_days": 30,
        "discount": 0.95,  # 95折
        "benefits": ["门票95折", "免费语音讲解", "优先客服"]
    },
    "yearly": {
        "name": "年度会员",
        "price": 199,
        "duration": "12个月",
        "duration_days": 365,
        "discount": 0.9,  # 9折
        "benefits": ["门票9折", "免费语音讲解", "优先客服", "行程规划优先", "积分双倍"]
    },
    "lifetime": {
        "name": "终身会员",
        "price": 399,
        "duration": "永久",
        "duration_days": -1,  # 永久
        "discount": 0.85,  # 85折
        "benefits": ["门票85折", "免费语音讲解", "专属客服", "行程规划优先", "积分双倍", "生日礼遇", "会员活动"]
    }
}

# 全部权益说明
ALL_BENEFITS = {
    "ticket_discount": "景点门票专属折扣",
    "voice_guide": "免费语音讲解",
    "priority_service": "优先客服服务",
    "trip_planning": "行程规划优先",
    "double_points": "积分双倍奖励",
    "birthday_gift": "生日专属礼遇",
    "member_events": "会员专属活动",
    "free_upgrade": "免费升级体验"
}


def membership_node(state: MembershipInput, config: RunnableConfig, runtime: Runtime[Context]) -> MembershipOutput:
    """
    title: 会员服务
    desc: 查询会员信息、订阅会员（支持收钱吧支付）、展示会员权益
    integrations: 大语言模型, 收钱吧支付
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/membership_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 获取参数
    user_id = state.user_id or ""
    action = state.action or "query"  # query/subscribe/renew/benefits
    plan_type = state.plan_type or "monthly"
    payment_method = state.payment_method or "wechat"
    
    # 根据操作类型处理
    if action == "query":
        # 查询会员信息（演示）
        return MembershipOutput(
            action="query",
            user_level="normal",
            expire_date="",
            benefits=[],
            discount_rate=1.0,
            order_id="",
            payment_url="",
            message="您当前是普通用户，暂无会员权益。开通会员享受更多优惠！"
        )
    
    elif action == "benefits":
        # 展示会员权益对比
        benefits_comparison = []
        for plan_key, plan_info in MEMBERSHIP_PLANS.items():
            benefits_comparison.append({
                "plan": plan_info["name"],
                "price": plan_info["price"],
                "duration": plan_info["duration"],
                "discount": f"{int(plan_info['discount']*10)}折",
                "benefits": plan_info["benefits"]
            })
        
        # 调用大模型生成权益说明
        up_tpl = Template(up)
        user_prompt = up_tpl.render(action="benefits", plans=benefits_comparison)
        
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
        
        return MembershipOutput(
            action="benefits",
            user_level="normal",
            expire_date="",
            benefits=benefits_comparison,
            discount_rate=1.0,
            order_id="",
            payment_url="",
            message=content
        )
    
    elif action in ["subscribe", "renew"]:
        # 订阅/续费会员
        plan_info = MEMBERSHIP_PLANS.get(plan_type, MEMBERSHIP_PLANS["monthly"])
        
        # 生成订单号
        order_id = f"VIP{int(time.time())}{uuid.uuid4().hex[:8].upper()}"
        
        # 调用收钱吧创建支付订单
        payment_result = create_payment_order(
            amount=plan_info["price"],
            title=f"桐庐旅游-{plan_info['name']}",
            order_id=order_id,
            pay_type=payment_method,
            description=f"会员订阅-{plan_info['duration']}"
        )
        
        if payment_result.get("success"):
            return MembershipOutput(
                action=action,
                user_level="pending",  # 待支付
                expire_date="",
                benefits=plan_info["benefits"],
                discount_rate=plan_info["discount"],
                order_id=order_id,
                payment_url=payment_result.get("pay_url", ""),
                qr_code=payment_result.get("qr_code", ""),
                message=f"会员订阅成功！{plan_info['name']}，价格{plan_info['price']}元，有效期{plan_info['duration']}。请扫码完成支付。"
            )
        else:
            # 演示模式或失败
            demo_mode = payment_result.get("demo_mode", False)
            if demo_mode:
                return MembershipOutput(
                    action=action,
                    user_level="pending",
                    expire_date="",
                    benefits=plan_info["benefits"],
                    discount_rate=plan_info["discount"],
                    order_id=order_id,
                    payment_url=f"https://demo.tonglu.com/vip/{order_id}",
                    qr_code="",
                    message=f"【演示模式】{payment_result.get('error')}。会员订阅：{plan_info['name']}，价格{plan_info['price']}元。请配置收钱吧后启用真实支付。"
                )
            else:
                return MembershipOutput(
                    action=action,
                    user_level="normal",
                    expire_date="",
                    benefits=[],
                    discount_rate=1.0,
                    order_id="",
                    payment_url="",
                    message=f"支付创建失败：{payment_result.get('error')}"
                )
    
    else:
        # 默认返回会员信息
        return MembershipOutput(
            action=action,
            user_level="normal",
            expire_date="",
            benefits=[],
            discount_rate=1.0,
            order_id="",
            payment_url="",
            message="欢迎使用会员服务！回复「会员权益」查看详细介绍。"
        )
