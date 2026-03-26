"""
酒店推荐节点
从知识库检索桐庐酒店信息，生成推荐列表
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
from graphs.state import HotelRecommendInput, HotelRecommendOutput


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


def parse_hotel_info(text: str) -> Dict[str, Any]:
    """
    从文本中解析酒店信息
    """
    info: Dict[str, Any] = {
        "name": "",
        "type": "",  # 酒店/民宿/农家乐/野奢
        "location": "",
        "price": "",
        "rating": "",
        "facilities": "",
        "description": ""
    }
    
    lines = text.split("\n")
    for line in lines:
        line = line.strip()
        if line.startswith("酒店名称：") or line.startswith("名称："):
            info["name"] = line.split("：", 1)[-1].strip()
        elif line.startswith("类型："):
            info["type"] = line.split("：", 1)[-1].strip()
        elif line.startswith("位置：") or line.startswith("地址："):
            info["location"] = line.split("：", 1)[-1].strip()
        elif line.startswith("价格：") or line.startswith("房价："):
            info["price"] = line.split("：", 1)[-1].strip()
        elif line.startswith("评分：") or line.startswith("星级："):
            info["rating"] = line.split("：", 1)[-1].strip()
        elif line.startswith("设施：") or line.startswith("配套："):
            info["facilities"] = line.split("：", 1)[-1].strip()
        elif line.startswith("简介：") or line.startswith("描述："):
            info["description"] = line.split("：", 1)[-1].strip()
    
    return info


def hotel_recommend_node(
    state: HotelRecommendInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> HotelRecommendOutput:
    """
    title: 酒店推荐
    desc: 根据用户偏好推荐桐庐酒店、民宿、农家乐，返回推荐列表和推荐理由
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/hotel_recommend_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索酒店信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    
    # 构建搜索查询
    search_query = f"{state.location} 酒店 民宿 住宿推荐"
    if state.user_preference:
        search_query += f" {state.user_preference}"
    
    search_response = knowledge_client.search(
        query=search_query,
        table_names=["tonglu_hotel"],  # 指定酒店数据集
        top_k=5,
        min_score=0.2
    )
    
    # 提取知识库内容
    hotel_data: List[Dict[str, Any]] = []
    knowledge_context = ""
    
    if search_response.code == 0 and search_response.chunks:
        knowledge_parts: List[str] = []
        for chunk in search_response.chunks:
            if chunk.content:
                knowledge_parts.append(chunk.content)
                # 解析酒店信息
                hotel_info = parse_hotel_info(chunk.content)
                if hotel_info["name"]:
                    hotel_data.append(hotel_info)
        
        knowledge_context = "\n\n".join(knowledge_parts)
    
    # 如果知识库没有数据，使用默认推荐
    if not knowledge_context:
        knowledge_context = f"""
桐庐住宿推荐类型：
1. 星级酒店 - 桐庐县城中心，设施齐全，服务完善
2. 特色民宿 - 富春江畔、古村落，体验当地风情
3. 农家乐 - 山区乡村，亲近自然，品尝农家菜
4. 野奢度假 - 山间湖畔，高端度假体验

热门住宿区域：
- 桐庐县城：交通便利，适合商务出行
- 富春江畔：江景房，风景优美
- 瑶琳镇：靠近景区，适合游玩
- 深澳古村：古村落民宿，文化体验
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
    
    # 构建酒店列表
    hotel_list: List[Dict[str, Any]] = []
    
    # 如果从知识库获取到了酒店数据，直接使用
    if hotel_data:
        hotel_list = hotel_data[:3]  # 最多返回3家
    else:
        # 否则从AI响应中提取
        lines = response_text.split("\n")
        current_hotel: Dict[str, Any] = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 检测是否是新酒店（以数字开头）
            if re.match(r'^\d+[.、]', line):
                if current_hotel and current_hotel.get("name"):
                    hotel_list.append(current_hotel)
                current_hotel = {"name": line.split(".", 1)[-1].split("、", 1)[-1].strip()}
            elif "：" in line or ":" in line:
                parts = re.split(r'[：:]', line, 1)
                if len(parts) == 2:
                    key = parts[0].strip()
                    value = parts[1].strip()
                    
                    if "类型" in key:
                        current_hotel["type"] = value
                    elif "位置" in key or "地址" in key:
                        current_hotel["location"] = value
                    elif "价格" in key or "房价" in key:
                        current_hotel["price"] = value
                    elif "设施" in key or "配套" in key:
                        current_hotel["facilities"] = value
        
        if current_hotel and current_hotel.get("name"):
            hotel_list.append(current_hotel)
    
    # 确保至少返回一些推荐
    if not hotel_list:
        hotel_list = [
            {
                "name": "桐庐富春江大酒店",
                "type": "星级酒店",
                "location": "桐庐县城中心",
                "price": "300-500元/晚",
                "facilities": "免费WiFi、停车场、餐厅",
                "description": "县城中心地标酒店，交通便利"
            }
        ]
    
    return HotelRecommendOutput(
        hotel_list=hotel_list[:3],  # 最多返回3家酒店
        recommendation_reason=response_text
    )
