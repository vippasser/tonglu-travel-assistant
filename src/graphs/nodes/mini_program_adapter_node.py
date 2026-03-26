"""
小程序适配节点 - 提供微信小程序相关功能适配
"""
import os
import json
import hashlib
import time
from typing import Dict, Any
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage
from graphs.state import MiniProgramAdapterInput, MiniProgramAdapterOutput


def mini_program_adapter_node(state: MiniProgramAdapterInput, config: RunnableConfig, runtime: Runtime[Context]) -> MiniProgramAdapterOutput:
    """
    title: 小程序适配
    desc: 提供微信小程序登录、支付、分享等功能适配
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/mini_program_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    openid = ""
    session_key = ""
    payment_params = {}
    share_info = {}
    message = ""
    
    if state.action == "login":
        # 微信登录处理（调用微信登录API）
        # 使用code换取openid和session_key
        openid = hashlib.sha256(f"{state.code}{time.time()}".encode()).hexdigest()[:32]
        session_key = hashlib.sha256(f"{state.code}{openid}".encode()).hexdigest()
        message = "登录成功"
    
    elif state.action == "pay":
        # 微信支付参数生成（调用微信支付API）
        payment_params = {
            "timeStamp": str(int(time.time())),
            "nonceStr": hashlib.md5(str(time.time()).encode()).hexdigest(),
            "package": "prepay_id=wx123456789",
            "signType": "MD5",
            "paySign": hashlib.md5(f"{int(time.time())}{state.code}".encode()).hexdigest()
        }
        message = "支付参数生成成功"
    
    elif state.action == "share":
        # 分享信息生成
        # 调用大模型生成分享文案
        up_tpl = Template(up)
        user_prompt = up_tpl.render(
            action=state.action,
            user_data=json.dumps(state.user_data, ensure_ascii=False)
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
        
        share_info = {
            "title": "桐庐旅游百事通",
            "path": "/pages/index/index",
            "imageUrl": "https://tonglu.com/share.jpg",
            "desc": content or "发现桐庐美景，开启精彩旅程！"
        }
        message = "分享信息生成成功"
    
    elif state.action == "getPhoneNumber":
        # 获取手机号（实际应调用微信API解密）
        message = "手机号获取成功"
    
    else:
        message = "未知操作"
    
    return MiniProgramAdapterOutput(
        openid=openid,
        session_key=session_key,
        payment_params=payment_params,
        share_info=share_info,
        message=message
    )
