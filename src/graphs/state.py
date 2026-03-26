"""
桐庐旅游百事通 - 状态定义
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from utils.file.file import File


# ==================== 全局状态 ====================

class GlobalState(BaseModel):
    """全局状态定义"""
    user_input: str = Field(default="", description="用户输入的文本或问题")
    user_image: Optional[File] = Field(default=None, description="用户上传的图片")
    user_audio: Optional[File] = Field(default=None, description="用户上传的音频")
    
    # 意图识别相关
    intent: str = Field(default="", description="识别出的用户意图")
    intent_confidence: float = Field(default=0.0, description="意图识别置信度")
    
    # 景点识别相关
    scenic_spot_name: str = Field(default="", description="识别出的景点名称")
    scenic_spot_description: str = Field(default="", description="景点描述")
    scenic_spot_location: str = Field(default="", description="景点位置")
    
    # 景点故事相关
    spot_story: str = Field(default="", description="生成的景点故事")
    story_audio_url: str = Field(default="", description="故事音频URL")
    story_audio_size: int = Field(default=0, description="音频文件大小（字节）")
    
    # 其他功能相关
    function_response: str = Field(default="", description="其他功能的响应结果")
    weather_info: Dict[str, Any] = Field(default_factory=dict, description="天气信息")
    weather_description: str = Field(default="", description="天气描述文本")
    restaurant_list: List[Dict[str, Any]] = Field(default_factory=list, description="餐厅列表")
    hotel_list: List[Dict[str, Any]] = Field(default_factory=list, description="酒店列表")
    
    # 错误处理
    error_message: str = Field(default="", description="错误信息")


# ==================== 图的输入输出 ====================

class GraphInput(BaseModel):
    """工作流的输入"""
    user_input: str = Field(default="", description="用户输入的文本或问题")
    user_image: Optional[File] = Field(default=None, description="用户上传的图片")
    user_audio: Optional[File] = Field(default=None, description="用户上传的音频")


class GraphOutput(BaseModel):
    """工作流的输出"""
    intent: str = Field(default="", description="识别出的用户意图")
    scenic_spot_name: str = Field(default="", description="识别出的景点名称")
    spot_story: str = Field(default="", description="生成的景点故事")
    story_audio_url: str = Field(default="", description="故事音频URL")
    story_audio_size: int = Field(default=0, description="音频文件大小（字节）")
    weather_description: str = Field(default="", description="天气描述")
    restaurant_list: List[Dict[str, Any]] = Field(default_factory=list, description="推荐餐厅列表")
    hotel_list: List[Dict[str, Any]] = Field(default_factory=list, description="推荐酒店列表")
    ticket_info: Dict[str, Any] = Field(default_factory=dict, description="门票信息")
    function_response: str = Field(default="", description="其他功能的响应结果")
    error_message: str = Field(default="", description="错误信息")


# ==================== 节点输入输出定义 ====================

# 1. 意图识别节点
class IntentRecognitionInput(BaseModel):
    """意图识别节点的输入"""
    user_input: str = Field(default="", description="用户输入的文本")
    user_image: Optional[File] = Field(default=None, description="用户上传的图片")


class IntentRecognitionOutput(BaseModel):
    """意图识别节点的输出"""
    intent: str = Field(..., description="识别出的用户意图：scenic_recognition（景点识别）、weather（天气）、restaurant（美食）、hotel（酒店）、ticket（购票）、other（其他）")
    confidence: float = Field(..., description="意图识别置信度 0-1")


# 2. 景点识别节点
class ScenicRecognitionInput(BaseModel):
    """景点识别节点的输入"""
    user_image: Optional[File] = Field(default=None, description="用户上传的图片")


class ScenicRecognitionOutput(BaseModel):
    """景点识别节点的输出"""
    scenic_spot_name: str = Field(..., description="识别出的景点名称")
    scenic_spot_description: str = Field(default="", description="景点简要描述")
    scenic_spot_location: str = Field(default="", description="景点位置信息")


# 3. 景点故事生成节点
class StoryGenerationInput(BaseModel):
    """景点故事生成节点的输入"""
    scenic_spot_name: str = Field(..., description="景点名称")
    scenic_spot_description: str = Field(default="", description="景点描述")


class StoryGenerationOutput(BaseModel):
    """景点故事生成节点的输出"""
    spot_story: str = Field(..., description="生成的景点故事，轻松有趣，不啰嗦")


# 4. 语音播报节点
class AudioBroadcastInput(BaseModel):
    """语音播报节点的输入"""
    spot_story: str = Field(..., description="要播报的故事文本")


class AudioBroadcastOutput(BaseModel):
    """语音播报节点的输出"""
    story_audio_url: str = Field(..., description="生成的音频URL")
    story_audio_size: int = Field(..., description="音频文件大小（字节）")


# 5. 天气服务节点
class WeatherServiceInput(BaseModel):
    """天气服务节点的输入"""
    location: str = Field(default="桐庐", description="查询地点")


class WeatherServiceOutput(BaseModel):
    """天气服务节点的输出"""
    weather_info: Dict[str, Any] = Field(..., description="天气信息")
    weather_description: str = Field(..., description="天气描述文本")


# 6. 美食推荐节点
class RestaurantRecommendInput(BaseModel):
    """美食推荐节点的输入"""
    user_preference: str = Field(default="", description="用户偏好（如：特色菜、价格区间等）")
    location: str = Field(default="桐庐", description="位置")


class RestaurantRecommendOutput(BaseModel):
    """美食推荐节点的输出"""
    restaurant_list: List[Dict[str, Any]] = Field(..., description="推荐餐厅列表")
    recommendation_reason: str = Field(..., description="推荐理由")


# 7. 酒店推荐节点
class HotelRecommendInput(BaseModel):
    """酒店推荐节点的输入"""
    user_preference: str = Field(default="", description="用户偏好（如：价格区间、房型等）")
    location: str = Field(default="桐庐", description="位置")


class HotelRecommendOutput(BaseModel):
    """酒店推荐节点的输出"""
    hotel_list: List[Dict[str, Any]] = Field(..., description="推荐酒店列表")
    recommendation_reason: str = Field(..., description="推荐理由")


# 8. 智能购票节点
class TicketServiceInput(BaseModel):
    """智能购票节点的输入"""
    scenic_spot: str = Field(default="", description="景点名称")
    user_input: str = Field(default="", description="用户输入")


class TicketServiceOutput(BaseModel):
    """智能购票节点的输出"""
    scenic_spot: str = Field(..., description="景点名称")
    ticket_info: Dict[str, Any] = Field(..., description="门票信息")
    price: str = Field(default="", description="门票价格")
    purchase_url: str = Field(default="", description="购票链接")
    discount_info: str = Field(default="", description="优惠信息")
    tips: str = Field(default="", description="购票提示")

