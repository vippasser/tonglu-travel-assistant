"""
美食推荐节点
从知识库检索桐庐特色餐厅，生成推荐列表
"""
import os
import json
import re
from typing import Dict, Any, List, Union
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient, KnowledgeClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import RestaurantRecommendInput, RestaurantRecommendOutput


def get_text_content(content: Union[str, List[Union[str, Dict[str, Any]]]]) -> str:
    """
    安全地从AIMessage.content中提取文本内容
    """
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        text_parts: List[str] = []
        for item in content:
            if isinstance(item, str):
                text_parts.append(item)
            elif isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        return " ".join(text_parts)
    return str(content)


def parse_restaurant_info(text: str) -> Dict[str, Any]:
    """
    从文本中解析餐厅信息
    """
    info: Dict[str, Any] = {
        "name": "",
        "location": "",
        "specialty": "",
        "price": "",
        "rating": "",
        "description": ""
    }
    
    lines = text.split("\n")
    for line in lines:
        line = line.strip()
        if line.startswith("餐厅名称：") or line.startswith("名称："):
            info["name"] = line.split("：", 1)[-1].strip()
        elif line.startswith("位置：") or line.startswith("地址："):
            info["location"] = line.split("：", 1)[-1].strip()
        elif line.startswith("特色菜：") or line.startswith("招牌菜："):
            info["specialty"] = line.split("：", 1)[-1].strip()
        elif line.startswith("人均：") or line.startswith("价格："):
            info["price"] = line.split("：", 1)[-1].strip()
        elif line.startswith("评分：") or line.startswith("星级："):
            info["rating"] = line.split("：", 1)[-1].strip()
        elif line.startswith("简介：") or line.startswith("描述："):
            info["description"] = line.split("：", 1)[-1].strip()
    
    return info


def restaurant_recommend_node(
    state: RestaurantRecommendInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> RestaurantRecommendOutput:
    """
    title: 美食推荐
    desc: 根据用户偏好推荐桐庐特色餐厅，返回餐厅列表和推荐理由
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/restaurant_recommend_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索餐厅信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    
    # 构建搜索查询
    search_query = f"{state.location} 特色餐厅 美食推荐"
    if state.user_preference:
        search_query += f" {state.user_preference}"
    
    search_response = knowledge_client.search(
        query=search_query,
        table_names=["tonglu_restaurant"],  # 指定餐厅数据集
        top_k=5,
        min_score=0.2
    )
    
    # 提取知识库内容
    restaurant_data: List[Dict[str, Any]] = []
    knowledge_context = ""
    
    if search_response.code == 0 and search_response.chunks:
        knowledge_parts: List[str] = []
        for chunk in search_response.chunks:
            if chunk.content:
                knowledge_parts.append(chunk.content)
                # 解析餐厅信息
                restaurant_info = parse_restaurant_info(chunk.content)
                if restaurant_info["name"]:
                    restaurant_data.append(restaurant_info)
        
        knowledge_context = "\n\n".join(knowledge_parts)
    
    # 如果知识库没有数据，使用默认推荐
    if not knowledge_context:
        knowledge_context = f"""
桐庐特色美食推荐：
1. 桐庐三宝 - 桐庐传统名菜，包括豆腐、鱼圆、肉圆
2. 清蒸石斑鱼 - 富春江野生石斑鱼，肉质鲜嫩
3. 索面 - 桐庐传统手工面食
4. 酒酿馒头 - 本地特色早点
5. 农家土鸡 - 山区散养土鸡，味道鲜美
"""
    
    # 使用Jinja2渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        location=state.location,
        user_preference=state.user_preference or "不限",
        knowledge_context=knowledge_context
    )
    
    # 构建消息
    messages = []
    messages.append(SystemMessage(content=sp))
    messages.append(HumanMessage(content=user_prompt))
    
    # 调用大模型
    client = LLMClient(ctx=ctx)
    
    response = client.invoke(
        messages=messages,
        model=llm_config.get("model", "doubao-seed-1-8-251228"),
        temperature=llm_config.get("temperature", 0.7),
        max_completion_tokens=llm_config.get("max_completion_tokens", 1500)
    )
    
    # 解析结果
    response_text = get_text_content(response.content).strip()
    
    # 构建餐厅列表
    restaurant_list: List[Dict[str, Any]] = []
    
    # 如果从知识库获取到了餐厅数据，直接使用
    if restaurant_data:
        restaurant_list = restaurant_data[:3]  # 最多返回3家
    else:
        # 否则从AI响应中提取
        # 简单解析，按行分割
        lines = response_text.split("\n")
        current_restaurant: Dict[str, Any] = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 检测是否是新餐厅（以数字开头）
            if re.match(r'^\d+[.、]', line):
                if current_restaurant and current_restaurant.get("name"):
                    restaurant_list.append(current_restaurant)
                current_restaurant = {"name": line.split(".", 1)[-1].split("、", 1)[-1].strip()}
            elif "：" in line or ":" in line:
                parts = re.split(r'[：:]', line, 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip()
                    
                    if "位置" in key or "地址" in key:
                        current_restaurant["location"] = value
                    elif "特色" in key or "招牌" in key:
                        current_restaurant["specialty"] = value
                    elif "人均" in key or "价格" in key:
                        current_restaurant["price"] = value
        
        if current_restaurant and current_restaurant.get("name"):
            restaurant_list.append(current_restaurant)
    
    # 确保至少返回一些推荐
    if not restaurant_list:
        restaurant_list = [
            {
                "name": "桐庐老街土菜馆",
                "location": "桐庐县城老街",
                "specialty": "桐庐三宝、清蒸石斑鱼",
                "price": "人均80元",
                "description": "本地人气餐厅，主打桐庐特色菜"
            }
        ]
    
    return RestaurantRecommendOutput(
        restaurant_list=restaurant_list[:3],  # 最多返回3家餐厅
        recommendation_reason=response_text
    )
