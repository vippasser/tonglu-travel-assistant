"""
找洗手间节点
帮助游客找到附近的洗手间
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
from graphs.state import FindRestroomInput, FindRestroomOutput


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


def find_restroom_node(
    state: FindRestroomInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> FindRestroomOutput:
    """
    title: 找洗手间
    desc: 帮助游客找到附近的洗手间位置
    integrations: 大语言模型, 知识库
    """
    ctx = runtime.context
    
    # 读取配置文件
    cfg_file = os.path.join(
        os.getenv("COZE_WORKSPACE_PATH", ""),
        config.get("metadata", {}).get("llm_cfg", "config/find_restroom_llm_cfg.json")
    )
    
    with open(cfg_file, "r", encoding="utf-8") as fd:
        _cfg: Dict[str, Any] = json.load(fd)
    
    llm_config: Dict[str, Any] = _cfg.get("config", {})
    sp: str = _cfg.get("sp", "")
    up: str = _cfg.get("up", "")
    
    # 从知识库检索洗手间信息
    knowledge_client = KnowledgeClient(ctx=ctx)
    search_response = knowledge_client.search(
        query=f"{state.location or state.scenic_spot} 洗手间 卫生间 厕所",
        top_k=3,
        min_score=0.2
    )
    
    knowledge_context = ""
    if search_response.code == 0 and search_response.chunks:
        knowledge_parts: List[str] = []
        for chunk in search_response.chunks:
            if chunk.content:
                knowledge_parts.append(chunk.content)
        knowledge_context = "\n\n".join(knowledge_parts)
    
    if not knowledge_context:
        knowledge_context = """
桐庐主要景点洗手间位置：
- 瑶琳仙境：景区入口处、溶洞出口处
- 大奇山：游客中心、半山腰休息区
- 严子陵钓台：景区入口、钓台附近
- 富春江游船：码头候船区
"""
    
    # 渲染用户提示词
    up_template = Template(up)
    user_prompt = up_template.render(
        location=state.location or "桐庐",
        scenic_spot=state.scenic_spot or "",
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
        temperature=llm_config.get("temperature", 0.5),
        max_completion_tokens=llm_config.get("max_completion_tokens", 500)
    )
    
    response_text = get_text_content(response.content).strip()
    
    # 从知识库和LLM响应中提取洗手间信息
    restrooms: List[Dict[str, Any]] = []
    
    # 首先从知识库提取洗手间信息
    if search_response.code == 0 and search_response.chunks:
        for chunk in search_response.chunks:
            if chunk.content:
                content_lines = chunk.content.split("\n")
                for content_line in content_lines:
                    content_line = content_line.strip()
                    if content_line and ("洗手间" in content_line or "卫生间" in content_line or "厕所" in content_line):
                        restroom_info: Dict[str, Any] = {
                            "name": content_line.split("：")[0] if "：" in content_line else content_line,
                            "location": content_line.split("：")[1].strip() if "：" in content_line else "景区内",
                            "distance": "请参考具体位置",
                            "facilities": "免费"
                        }
                        restrooms.append(restroom_info)
    
    # 如果知识库没有信息，从LLM响应中解析
    if not restrooms and response_text:
        lines = response_text.split("\n")
        for line in lines:
            line = line.strip()
            if line and ("洗手间" in line or "卫生间" in line or "-" in line):
                restroom_info: Dict[str, Any] = {}
                if "：" in line:
                    parts = line.split("：")
                    restroom_info["name"] = parts[0].strip()
                    restroom_info["location"] = parts[1].strip() if len(parts) > 1 else "景区内"
                elif "-" in line:
                    parts = line.split("-")
                    restroom_info["name"] = parts[0].strip()
                    restroom_info["location"] = parts[1].strip() if len(parts) > 1 else "景区内"
                else:
                    restroom_info["name"] = line
                    restroom_info["location"] = "景区内"
                
                restroom_info["distance"] = "请参考具体位置"
                restroom_info["facilities"] = "免费"
                restrooms.append(restroom_info)
    
    # 如果仍然没有信息，提供默认信息
    if not restrooms:
        location_name = state.scenic_spot or state.location or "当前位置"
        restrooms = [
            {
                "name": f"{location_name}游客中心洗手间",
                "location": "游客中心一楼",
                "distance": "约50米",
                "facilities": "免费、无障碍设施"
            },
            {
                "name": f"{location_name}停车场洗手间",
                "location": "停车场入口处",
                "distance": "约100米",
                "facilities": "免费"
            }
        ]
    
    # 使用LLM响应作为最近洗手间信息
    if restrooms:
        nearest_restroom = restrooms[0]
        nearest = f"最近的洗手间：{nearest_restroom.get('name', '洗手间')}，位置：{nearest_restroom.get('location', '景区内')}，距离：{nearest_restroom.get('distance', '请参考具体位置')}"
    else:
        nearest = "未找到附近的洗手间信息，建议咨询景区工作人员。"
    
    # 从LLM响应中提取提示信息
    tips = response_text if response_text else "景区洗手间一般分布在游客中心、停车场和景区内主要休息区。建议在进入景区前先使用洗手间，景区内的洗手间可能需要排队。"
    
    return FindRestroomOutput(
        restrooms=restrooms,
        nearest=nearest,
        tips=tips
    )
