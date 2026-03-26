"""
个性化推荐节点 - 基于用户画像进行个性化推荐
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
from graphs.state import PersonalizedRecommendInput, PersonalizedRecommendOutput


def personalized_recommend_node(state: PersonalizedRecommendInput, config: RunnableConfig, runtime: Runtime[Context]) -> PersonalizedRecommendOutput:
    """
    title: 个性化推荐
    desc: 基于用户画像和行为数据，提供个性化的景点、餐厅、酒店推荐
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/personalized_recommend_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        user_id=state.user_id,
        user_profile=json.dumps(state.user_profile, ensure_ascii=False),
        recommend_type=state.recommend_type,
        location=state.location
    )
    
    # 调用大模型生成推荐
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
    
    # 解析响应
    content = response.content
    if isinstance(content, list):
        content = " ".join([item.get("text", "") for item in content if isinstance(item, dict) and item.get("type") == "text"])
    
    try:
        recommend_data = json.loads(content)
    except json.JSONDecodeError:
        recommend_data = {
            "recommendations": [],
            "reason": content,
            "match_score": 0.75
        }
    
    return PersonalizedRecommendOutput(
        recommendations=recommend_data.get("recommendations", []),
        reason=recommend_data.get("reason", ""),
        match_score=recommend_data.get("match_score", 0.0)
    )
