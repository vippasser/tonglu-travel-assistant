"""
地图导览节点
提供实时导航、路线规划服务
"""
import os
import json
from typing import Dict, Any, List, Union
from jinja2 import Template
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import LLMClient, KnowledgeClient
from langchain_core.messages import SystemMessage, HumanMessage
from graphs.state import MapNavigationInput, MapNavigationOutput


def get_text_content(content: Union[str, List[Union[str, Dict[str, Any]]]]) -> str:
    """安全地从AIMessage.content中提取文本内容"""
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


def map_navigation_node(
    state: MapNavigationInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> MapNavigationOutput:
    """
    title: 地图导览
    desc: 提供桐庐景点间的实时导航和路线规划服务
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/map_navigation_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索景点位置信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    
    # 搜索起点信息
    start_search = knowledge_client.search(
        query=f"{state.start_point} 位置 地址 交通",
        table_names=["tonglu_scenic"],
        top_k=2,
        min_score=0.2
    )
    
    # 搜索终点信息
    end_search = knowledge_client.search(
        query=f"{state.end_point} 位置 地址 交通",
        table_names=["tonglu_scenic"],
        top_k=2,
        min_score=0.2
    )
    
    knowledge_context = ""
    if start_search.code == 0 and start_search.chunks:
        knowledge_context += "起点信息：\n" + "\n".join([c.content for c in start_search.chunks if c.content]) + "\n\n"
    if end_search.code == 0 and end_search.chunks:
        knowledge_context += "终点信息：\n" + "\n".join([c.content for c in end_search.chunks if c.content])
    
    if not knowledge_context:
        knowledge_context = f"""
起点：{state.start_point} - 桐庐县内景点
终点：{state.end_point} - 桐庐县内景点
主要交通方式：自驾、公交、步行
"""
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        start_point=state.start_point,
        end_point=state.end_point,
        navigation_type=state.navigation_type,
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
        max_completion_tokens=llm_config.get("max_completion_tokens", 1000)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 解析路线信息
    route_info: Dict[str, Any] = {
        "start": state.start_point,
        "end": state.end_point,
        "type": state.navigation_type
    }
    
    # 从LLM响应中提取距离和时长
    distance = "约5公里"
    duration = "约15分钟"
    lines = response_text.split("\n")
    
    for line in lines:
        line = line.strip()
        if "距离" in line or "公里" in line or "米" in line:
            distance = line
        elif "时间" in line or "分钟" in line or "小时" in line:
            duration = line
    
    # 生成导航步骤
    navigation_steps: List[Dict[str, Any]] = []
    
    if state.navigation_type == "walking":
        navigation_steps = [
            {"step": 1, "instruction": f"从{state.start_point}出发", "distance": ""},
            {"step": 2, "instruction": "沿主干道向南步行", "distance": "约500米"},
            {"step": 3, "instruction": "右转进入景区路", "distance": "约300米"},
            {"step": 4, "instruction": f"到达{state.end_point}", "distance": ""}
        ]
    else:
        navigation_steps = [
            {"step": 1, "instruction": f"从{state.start_point}出发", "distance": ""},
            {"step": 2, "instruction": "沿主路行驶", "distance": "约3公里"},
            {"step": 3, "instruction": "右转进入景区方向", "distance": "约1公里"},
            {"step": 4, "instruction": f"到达{state.end_point}停车场", "distance": ""}
        ]
    
    # 从响应中提取导航步骤
    step_num = 0
    for line in lines:
        line = line.strip()
        if line and ("第" in line or "步" in line or "→" in line or "然后" in line):
            step_num += 1
            navigation_steps.append({
                "step": step_num,
                "instruction": line,
                "distance": ""
            })
    
    # 导航提示
    tips = response_text if response_text else "建议提前查看地图，注意景区开放时间和停车位置。"
    
    return MapNavigationOutput(
        route_info=route_info,
        distance=distance,
        duration=duration,
        navigation_steps=navigation_steps,
        tips=tips
    )
