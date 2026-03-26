"""
桐庐旅游百事通 - 主工作流编排
"""
from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime

from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    IntentRecognitionInput,
    IntentRecognitionOutput
)

from graphs.nodes.intent_recognition_node import intent_recognition_node
from graphs.nodes.scenic_recognition_node import scenic_recognition_node
from graphs.nodes.story_generation_node import story_generation_node
from graphs.nodes.audio_broadcast_node import audio_broadcast_node
from graphs.nodes.weather_service_node import weather_service_node
from graphs.nodes.restaurant_recommend_node import restaurant_recommend_node
from graphs.nodes.hotel_recommend_node import hotel_recommend_node
from graphs.nodes.ticket_service_node import ticket_service_node
from graphs.nodes.trip_planning_node import trip_planning_node
from graphs.nodes.ai_companion_node import ai_companion_node
from graphs.nodes.scenic_map_node import scenic_map_node
from graphs.nodes.find_restroom_node import find_restroom_node
from graphs.nodes.map_navigation_node import map_navigation_node
from graphs.nodes.travel_guide_node import travel_guide_node
from graphs.nodes.translation_node import translation_node


# ==================== 条件判断函数 ====================

def route_by_intent(state: IntentRecognitionOutput) -> str:
    """
    title: 意图路由
    desc: 根据识别出的意图，决定后续处理流程
    """
    intent = state.intent
    
    if intent == "scenic_recognition":
        return "景点识别"
    elif intent == "weather":
        return "天气服务"
    elif intent == "restaurant":
        return "美食推荐"
    elif intent == "hotel":
        return "酒店推荐"
    elif intent == "ticket":
        return "购票服务"
    elif intent == "trip_planning":
        return "行程规划"
    elif intent == "ai_companion":
        return "AI伴游"
    elif intent == "scenic_map":
        return "景点地图"
    elif intent == "find_restroom":
        return "找洗手间"
    elif intent == "map_navigation":
        return "地图导览"
    elif intent == "travel_guide":
        return "攻略种草"
    elif intent == "translation":
        return "翻译助手"
    else:
        return "其他服务"


# ==================== 主图编排 ====================

# 创建状态图
builder = StateGraph(
    GlobalState,
    input_schema=GraphInput,
    output_schema=GraphOutput
)

# 添加节点
# 1. 意图识别节点
builder.add_node(
    "intent_recognition",
    intent_recognition_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/intent_recognition_llm_cfg.json"
    }
)

# 2. 景点识别节点
builder.add_node(
    "scenic_recognition",
    scenic_recognition_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/scenic_recognition_llm_cfg.json"
    }
)

# 3. 景点故事生成节点
builder.add_node(
    "story_generation",
    story_generation_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/story_generation_llm_cfg.json"
    }
)

# 4. 语音播报节点
builder.add_node(
    "audio_broadcast",
    audio_broadcast_node
)

# 5. 天气服务节点
builder.add_node(
    "weather_service",
    weather_service_node
)

# 6. 美食推荐节点
builder.add_node(
    "restaurant_recommend",
    restaurant_recommend_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/restaurant_recommend_llm_cfg.json"
    }
)

# 7. 酒店推荐节点
builder.add_node(
    "hotel_recommend",
    hotel_recommend_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/hotel_recommend_llm_cfg.json"
    }
)

# 8. 智能购票节点
builder.add_node(
    "ticket_service",
    ticket_service_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/ticket_service_llm_cfg.json"
    }
)

# 9. 行程规划节点
builder.add_node(
    "trip_planning",
    trip_planning_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/trip_planning_llm_cfg.json"
    }
)

# 10. AI伴游节点
builder.add_node(
    "ai_companion",
    ai_companion_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/ai_companion_llm_cfg.json"
    }
)

# 11. 景点地图节点
builder.add_node(
    "scenic_map",
    scenic_map_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/scenic_map_llm_cfg.json"
    }
)

# 12. 找洗手间节点
builder.add_node(
    "find_restroom",
    find_restroom_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/find_restroom_llm_cfg.json"
    }
)

# 13. 地图导览节点
builder.add_node(
    "map_navigation",
    map_navigation_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/map_navigation_llm_cfg.json"
    }
)

# 14. 攻略种草节点
builder.add_node(
    "travel_guide",
    travel_guide_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/travel_guide_llm_cfg.json"
    }
)

# 15. 翻译助手节点
builder.add_node(
    "translation",
    translation_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/translation_llm_cfg.json"
    }
)

# 设置入口点
builder.set_entry_point("intent_recognition")

# 添加条件分支 - 根据意图路由
builder.add_conditional_edges(
    source="intent_recognition",
    path=route_by_intent,
    path_map={
        "景点识别": "scenic_recognition",
        "天气服务": "weather_service",
        "美食推荐": "restaurant_recommend",
        "酒店推荐": "hotel_recommend",
        "购票服务": "ticket_service",
        "行程规划": "trip_planning",
        "AI伴游": "ai_companion",
        "景点地图": "scenic_map",
        "找洗手间": "find_restroom",
        "地图导览": "map_navigation",
        "攻略种草": "travel_guide",
        "翻译助手": "translation",
        "其他服务": END
    }
)

# 景点识别流程
builder.add_edge("scenic_recognition", "story_generation")
builder.add_edge("story_generation", "audio_broadcast")
builder.add_edge("audio_broadcast", END)

# 天气服务流程
builder.add_edge("weather_service", END)

# 美食推荐流程
builder.add_edge("restaurant_recommend", END)

# 酒店推荐流程
builder.add_edge("hotel_recommend", END)

# 购票服务流程
builder.add_edge("ticket_service", END)

# 行程规划流程
builder.add_edge("trip_planning", END)

# AI伴游流程
builder.add_edge("ai_companion", END)

# 景点地图流程
builder.add_edge("scenic_map", END)

# 找洗手间流程
builder.add_edge("find_restroom", END)

# 地图导览流程
builder.add_edge("map_navigation", END)

# 攻略种草流程
builder.add_edge("travel_guide", END)

# 翻译助手流程
builder.add_edge("translation", END)

# 编译图
main_graph = builder.compile()
