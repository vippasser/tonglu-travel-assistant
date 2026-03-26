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
from graphs.nodes.travel_diary_node import travel_diary_node
from graphs.nodes.ai_video_node import ai_video_node
from graphs.nodes.travel_report_node import travel_report_node
from graphs.nodes.checkin_ranking_node import checkin_ranking_node
from graphs.nodes.lucky_draw_node import lucky_draw_node
from graphs.nodes.festival_event_node import festival_event_node
from graphs.nodes.feedback_node import feedback_node

# 商业化功能节点
from graphs.nodes.user_profile_node import user_profile_node
from graphs.nodes.personalized_recommend_node import personalized_recommend_node
from graphs.nodes.ticket_payment_node import ticket_payment_node
from graphs.nodes.realtime_navigation_node import realtime_navigation_node
from graphs.nodes.product_recommend_node import product_recommend_node
from graphs.nodes.affiliate_link_node import affiliate_link_node
from graphs.nodes.ad_service_node import ad_service_node
from graphs.nodes.membership_node import membership_node
from graphs.nodes.redis_cache_node import redis_cache_node
from graphs.nodes.mini_program_adapter_node import mini_program_adapter_node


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
    elif intent == "travel_diary":
        return "游记文案"
    elif intent == "ai_video":
        return "AI视频"
    elif intent == "travel_report":
        return "游历报告"
    elif intent == "checkin_ranking":
        return "打卡排名"
    elif intent == "lucky_draw":
        return "祈福抽签"
    elif intent == "festival_event":
        return "节日活动"
    elif intent == "feedback":
        return "游客反馈"
    # 商业化服务意图
    elif intent == "user_profile":
        return "用户画像"
    elif intent == "personalized_recommend":
        return "个性化推荐"
    elif intent == "ticket_payment":
        return "购票支付"
    elif intent == "realtime_navigation":
        return "实时导航"
    elif intent == "product_recommend":
        return "商品推荐"
    elif intent == "affiliate_link":
        return "推广链接"
    elif intent == "ad_service":
        return "广告服务"
    elif intent == "membership":
        return "会员服务"
    elif intent == "mini_program":
        return "小程序适配"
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

# 16. 游记文案生成节点
builder.add_node(
    "travel_diary",
    travel_diary_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/travel_diary_llm_cfg.json"
    }
)

# 17. AI特效视频节点
builder.add_node(
    "ai_video",
    ai_video_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/ai_video_llm_cfg.json"
    }
)

# 18. 游历报告节点
builder.add_node(
    "travel_report",
    travel_report_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/travel_report_llm_cfg.json"
    }
)

# 19. 打卡排名节点
builder.add_node(
    "checkin_ranking",
    checkin_ranking_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/checkin_ranking_llm_cfg.json"
    }
)

# 20. 祈福抽签节点
builder.add_node(
    "lucky_draw",
    lucky_draw_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/lucky_draw_llm_cfg.json"
    }
)

# 21. 节日活动节点
builder.add_node(
    "festival_event",
    festival_event_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/festival_event_llm_cfg.json"
    }
)

# 22. 游客反馈节点
builder.add_node(
    "feedback",
    feedback_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/feedback_llm_cfg.json"
    }
)

# ==================== 商业化功能节点 ====================

# 23. 用户画像节点
builder.add_node(
    "user_profile",
    user_profile_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/user_profile_llm_cfg.json"
    }
)

# 24. 个性化推荐节点
builder.add_node(
    "personalized_recommend",
    personalized_recommend_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/personalized_recommend_llm_cfg.json"
    }
)

# 25. 购票支付节点
builder.add_node(
    "ticket_payment",
    ticket_payment_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/ticket_payment_llm_cfg.json"
    }
)

# 26. 实时导航节点
builder.add_node(
    "realtime_navigation",
    realtime_navigation_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/realtime_navigation_llm_cfg.json"
    }
)

# 27. 商品推荐节点
builder.add_node(
    "product_recommend",
    product_recommend_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/product_recommend_llm_cfg.json"
    }
)

# 28. 推广链接节点
builder.add_node(
    "affiliate_link",
    affiliate_link_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/affiliate_link_llm_cfg.json"
    }
)

# 29. 广告服务节点
builder.add_node(
    "ad_service",
    ad_service_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/ad_service_llm_cfg.json"
    }
)

# 30. 会员服务节点
builder.add_node(
    "membership",
    membership_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/membership_llm_cfg.json"
    }
)

# 31. Redis缓存节点
builder.add_node(
    "redis_cache",
    redis_cache_node
)

# 32. 小程序适配节点
builder.add_node(
    "mini_program_adapter",
    mini_program_adapter_node,
    metadata={
        "type": "agent",
        "llm_cfg": "config/mini_program_llm_cfg.json"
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
        "游记文案": "travel_diary",
        "AI视频": "ai_video",
        "游历报告": "travel_report",
        "打卡排名": "checkin_ranking",
        "祈福抽签": "lucky_draw",
        "节日活动": "festival_event",
        "游客反馈": "feedback",
        # 商业化服务路由
        "用户画像": "user_profile",
        "个性化推荐": "personalized_recommend",
        "购票支付": "ticket_payment",
        "实时导航": "realtime_navigation",
        "商品推荐": "product_recommend",
        "推广链接": "affiliate_link",
        "广告服务": "ad_service",
        "会员服务": "membership",
        "小程序适配": "mini_program_adapter",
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

# 游记文案流程
builder.add_edge("travel_diary", END)

# AI视频流程
builder.add_edge("ai_video", END)

# 游历报告流程
builder.add_edge("travel_report", END)

# 打卡排名流程
builder.add_edge("checkin_ranking", END)

# 祈福抽签流程
builder.add_edge("lucky_draw", END)

# 节日活动流程
builder.add_edge("festival_event", END)

# 游客反馈流程
builder.add_edge("feedback", END)

# ==================== 商业化功能流程 ====================

# 用户画像流程
builder.add_edge("user_profile", END)

# 个性化推荐流程
builder.add_edge("personalized_recommend", END)

# 购票支付流程
builder.add_edge("ticket_payment", END)

# 实时导航流程
builder.add_edge("realtime_navigation", END)

# 商品推荐流程
builder.add_edge("product_recommend", END)

# 推广链接流程
builder.add_edge("affiliate_link", END)

# 广告服务流程
builder.add_edge("ad_service", END)

# 会员服务流程
builder.add_edge("membership", END)

# Redis缓存流程
builder.add_edge("redis_cache", END)

# 小程序适配流程
builder.add_edge("mini_program_adapter", END)

# 编译图
main_graph = builder.compile()
