"""
天气服务节点
使用web-search获取实时天气信息
"""
import re
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import SearchClient
from graphs.state import WeatherServiceInput, WeatherServiceOutput


def weather_service_node(
    state: WeatherServiceInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> WeatherServiceOutput:
    """
    title: 天气服务
    desc: 查询桐庐实时天气信息，返回温度、天气状况、风力等
    integrations: Web搜索
    """
    ctx = runtime.context
    
    # 初始化搜索客户端
    client = SearchClient(ctx=ctx)
    
    # 构建搜索查询
    query = f"{state.location}天气 今日实时"
    
    # 搜索天气信息
    response = client.web_search_with_summary(
        query=query,
        count=3
    )
    
    # 提取天气信息
    weather_info: Dict[str, Any] = {
        "location": state.location,
        "temperature": "",
        "weather": "",
        "wind": "",
        "humidity": "",
        "air_quality": ""
    }
    
    # 从搜索结果中提取信息
    if response.web_items:
        for item in response.web_items:
            snippet = item.snippet or ""
            
            # 提取温度
            temp_match = re.search(r'(\d+[-~]\d+℃|\d+℃)', snippet)
            if temp_match and not weather_info["temperature"]:
                weather_info["temperature"] = temp_match.group(1)
            
            # 提取天气状况
            weather_keywords = ["晴", "多云", "阴", "雨", "雪", "雾", "霾"]
            for keyword in weather_keywords:
                if keyword in snippet and not weather_info["weather"]:
                    weather_info["weather"] = keyword
                    break
            
            # 提取风力
            wind_match = re.search(r'(\d+级风|微风|东风|西风|南风|北风)', snippet)
            if wind_match and not weather_info["wind"]:
                weather_info["wind"] = wind_match.group(1)
            
            # 提取湿度
            humidity_match = re.search(r'湿度[:：]\s*(\d+%)', snippet)
            if humidity_match and not weather_info["humidity"]:
                weather_info["humidity"] = humidity_match.group(1)
    
    # 如果有AI摘要，使用摘要信息
    if response.summary:
        weather_info["summary"] = response.summary
    
    # 生成友好的天气描述
    temp = weather_info.get("temperature", "未知")
    weather = weather_info.get("weather", "未知")
    wind = weather_info.get("wind", "")
    
    description = f"{state.location}今日天气：{weather}，温度{temp}"
    if wind:
        description += f"，{wind}"
    
    # 根据天气给出游玩建议
    suggestions = []
    if "雨" in weather:
        suggestions.append("建议携带雨具")
    elif "晴" in weather:
        suggestions.append("适合户外游玩")
    elif "高温" in weather or "30℃" in temp or "35℃" in temp:
        suggestions.append("注意防晒防暑")
    elif "低温" in weather or "0℃" in temp or "-10℃" in temp:
        suggestions.append("注意保暖")
    
    if suggestions:
        description += "。" + "，".join(suggestions) + "。"
    
    return WeatherServiceOutput(
        weather_info=weather_info,
        weather_description=description
    )
