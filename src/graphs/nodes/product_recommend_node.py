"""
商品推荐节点 - 推荐旅游商品、纪念品、特产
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
from graphs.state import ProductRecommendInput, ProductRecommendOutput


def product_recommend_node(state: ProductRecommendInput, config: RunnableConfig, runtime: Runtime[Context]) -> ProductRecommendOutput:
    """
    title: 商品推荐
    desc: 推荐桐庐特产、纪念品、旅游商品，支持一键添加购物车
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH", ""), "config/product_recommend_llm_cfg.json")
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 渲染用户提示词
    up_tpl = Template(up)
    user_prompt = up_tpl.render(
        user_id=state.user_id,
        scenic_spot=state.scenic_spot,
        product_type=state.product_type,
        user_input=state.user_input
    )
    
    # 调用大模型生成商品推荐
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
        product_data = json.loads(content)
    except json.JSONDecodeError:
        # 默认商品数据
        product_data = {
            "products": [
                {
                    "id": "TL001",
                    "name": "桐庐雪水云绿茶",
                    "price": 168,
                    "description": "桐庐特产高山云雾茶",
                    "category": "food",
                    "image": "https://example.com/tea.jpg",
                    "one_click_add": True
                },
                {
                    "id": "TL002",
                    "name": "瑶琳仙境纪念品套装",
                    "price": 99,
                    "description": "精美纪念品套装",
                    "category": "souvenir",
                    "image": "https://example.com/souvenir.jpg",
                    "one_click_add": True
                }
            ],
            "category": state.product_type,
            "promotion_info": "限时特惠：满200减30",
            "one_click_add": True
        }
    
    return ProductRecommendOutput(
        products=product_data.get("products", []),
        category=product_data.get("category", ""),
        promotion_info=product_data.get("promotion_info", ""),
        one_click_add=product_data.get("one_click_add", True)
    )
