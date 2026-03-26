"""
用户画像节点 - 分析用户行为，构建用户画像
"""
import os
import json
from typing import Dict, Any
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient
from langchain_core.messages import HumanMessage, SystemMessage
from graphs.state import UserProfileInput, UserProfileOutput


def user_profile_node(state: UserProfileInput, config: RunnableConfig, runtime: Runtime[Context]) -> UserProfileOutput:
    """
    title: 用户画像分析
    desc: 分析用户行为数据，构建用户画像，包括偏好标签、旅游历史、推荐分数
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/user_profile_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        user_id=state.user_id,
        user_input=state.user_input,
        behavior_data=json.dumps(state.behavior_data, ensure_ascii=False)
    )
    
    # 调用大模型分析用户画像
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
    
    # 解析响应
    content = response.content
    if isinstance(content, list):
        content = " ".join([item.get("text", "") for item in content if isinstance(item, dict) and item.get("type") == "text"])
    
    try:
        profile_data = json.loads(content)
    except json.JSONDecodeError:
        # 如果解析失败，返回默认结构
        profile_data = {
            "user_profile": {"user_id": state.user_id, "analysis": content},
            "preference_tags": ["自然风光", "美食探索"],
            "travel_history": [],
            "recommendation_score": {"scenic": 0.8, "restaurant": 0.7, "hotel": 0.6}
        }
    
    return UserProfileOutput(
        user_profile=profile_data.get("user_profile", {}),
        preference_tags=profile_data.get("preference_tags", []),
        travel_history=profile_data.get("travel_history", []),
        recommendation_score=profile_data.get("recommendation_score", {})
    )
