"""
语音播报节点
将景点故事转换为语音输出
"""
import os
from typing import Dict, Any
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_coding_dev_sdk import TTSClient
from graphs.state import AudioBroadcastInput, AudioBroadcastOutput


def audio_broadcast_node(
    state: AudioBroadcastInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> AudioBroadcastOutput:
    """
    title: 语音播报
    desc: 将景点故事转换为自然流畅的语音输出，使用轻快的女性声音
    integrations: 语音合成(TTS)
    """
    ctx = runtime.context
    
    # 初始化TTS客户端
    client = TTSClient(ctx=ctx)
    
    # 调用TTS合成语音
    # 使用轻快的女性声音，语速稍快一点
    audio_url, audio_size = client.synthesize(
        uid="tonglu_tourism_assistant",
        text=state.spot_story,
        speaker="zh_female_vv_uranus_bigtts",  # 中文女声，适合语音播报
        audio_format="mp3",
        sample_rate=24000,
        speech_rate=10,  # 语速稍快，更轻快
        loudness_rate=0
    )
    
    return AudioBroadcastOutput(
        story_audio_url=audio_url,
        story_audio_size=audio_size
    )
