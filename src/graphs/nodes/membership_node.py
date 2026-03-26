"""
会员服务节点 - 管理会员等级、权益、订阅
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
from graphs.state import MembershipInput, MembershipOutput


def membership_node(state: MembershipInput, config: RunnableConfig, runtime: Runtime[Context]) -> MembershipOutput:
    """
    title: 会员服务
    desc: 查询会员信息、升级会员、续费、展示会员权益
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/membership_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 会员等级配置
    membership_plans = {
        "monthly": {"price": 29.9, "duration": "1个月", "discount": 0.9},
        "yearly": {"price": 199, "duration": "12个月", "discount": 0.85},
        "lifetime": {"price": 399, "duration": "永久", "discount": 0.8}
    }
    
    # 会员权益列表
    benefits_list = [
        "景点门票专属折扣",
        "优先购票通道",
        "专属客服服务",
        "免费语音讲解",
        "行程规划优先",
        "积分双倍奖励"
    ]
    
    # 根据操作类型处理
    if state.action == "query":
        # 查询会员信息（从会员服务获取）
        membership_info = {
            "user_id": state.user_id,
            "is_member": False,
            "expire_date": "",
            "membership_type": "",
            "points": 0
        }
        payment_url = ""
    elif state.action == "upgrade" or state.action == "renew":
        # 生成支付链接（调用支付服务）
        plan = membership_plans.get(state.membership_type, membership_plans["monthly"])
        membership_info = {
            "user_id": state.user_id,
            "membership_type": state.membership_type,
            "price": plan["price"],
            "duration": plan["duration"],
            "discount": plan["discount"]
        }
        payment_url = f"https://pay.tonglu.com/membership/{state.membership_type}?user={state.user_id}"
    else:
        membership_info = {"user_id": state.user_id}
        payment_url = ""
    
    # 调用大模型生成会员说明
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        user_id=state.user_id,
        action=state.action,
        membership_type=state.membership_type,
        membership_info=json.dumps(membership_info, ensure_ascii=False)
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
    
    # 升级选项
    upgrade_options = [
        {"type": "monthly", "price": 29.9, "duration": "1个月", "features": ["门票9折", "积分双倍"]},
        {"type": "yearly", "price": 199, "duration": "12个月", "features": ["门票85折", "优先购票", "专属客服"]},
        {"type": "lifetime", "price": 399, "duration": "永久", "features": ["门票8折", "所有权益", "永久有效"]}
    ]
    
    return MembershipOutput(
        membership_info=membership_info,
        benefits=benefits_list,
        upgrade_options=upgrade_options,
        payment_url=payment_url
    )
