"""
桐庐旅游百事通 - 状态定义（含商业化功能）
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
    
    # 用户信息
    user_id: str = Field(default="", description="用户ID")
    user_profile: Dict[str, Any] = Field(default_factory=dict, description="用户画像数据")
    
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
    
    # 商业化相关
    product_list: List[Dict[str, Any]] = Field(default_factory=list, description="商品列表")
    order_info: Dict[str, Any] = Field(default_factory=dict, description="订单信息")
    affiliate_link: str = Field(default="", description="推广链接")
    ad_info: Dict[str, Any] = Field(default_factory=dict, description="广告信息")
    membership_info: Dict[str, Any] = Field(default_factory=dict, description="会员信息")
    
    # 缓存相关
    cache_hit: bool = Field(default=False, description="是否命中缓存")
    cache_key: str = Field(default="", description="缓存键")
    
    # 错误处理
    error_message: str = Field(default="", description="错误信息")


# ==================== 图的输入输出 ====================

class GraphInput(BaseModel):
    """工作流的输入"""
    user_input: str = Field(default="", description="用户输入的文本或问题")
    user_id: str = Field(default="", description="用户ID（可选）")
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
    product_list: List[Dict[str, Any]] = Field(default_factory=list, description="推荐商品列表")
    ad_info: Dict[str, Any] = Field(default_factory=dict, description="广告信息")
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
    intent: str = Field(..., description="识别出的用户意图")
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
    user_preference: str = Field(default="", description="用户偏好")
    location: str = Field(default="桐庐", description="位置")


class RestaurantRecommendOutput(BaseModel):
    """美食推荐节点的输出"""
    restaurant_list: List[Dict[str, Any]] = Field(..., description="推荐餐厅列表")
    recommendation_reason: str = Field(..., description="推荐理由")


# 7. 酒店推荐节点
class HotelRecommendInput(BaseModel):
    """酒店推荐节点的输入"""
    user_preference: str = Field(default="", description="用户偏好")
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


# 9. 行程规划节点
class TripPlanningInput(BaseModel):
    """行程规划节点的输入"""
    duration: str = Field(default="1天", description="行程时长")
    preferences: str = Field(default="", description="用户偏好")
    user_input: str = Field(default="", description="用户输入")


class TripPlanningOutput(BaseModel):
    """行程规划节点的输出"""
    itinerary: List[Dict[str, Any]] = Field(..., description="行程安排列表")
    summary: str = Field(..., description="行程概述")
    tips: str = Field(default="", description="行程建议")


# 10. AI伴游节点
class AICompanionInput(BaseModel):
    """AI伴游节点的输入"""
    user_question: str = Field(default="", description="用户问题")
    current_location: str = Field(default="", description="当前位置")
    user_input: str = Field(default="", description="用户输入")


class AICompanionOutput(BaseModel):
    """AI伴游节点的输出"""
    response: str = Field(..., description="AI回复")
    suggestions: List[str] = Field(default_factory=list, description="推荐内容")
    audio_url: str = Field(default="", description="语音回复URL")


# 11. 景点地图节点
class ScenicMapInput(BaseModel):
    """景点地图节点的输入"""
    area: str = Field(default="桐庐", description="区域")
    scenic_type: str = Field(default="", description="景点类型")


class ScenicMapOutput(BaseModel):
    """景点地图节点的输出"""
    scenic_spots: List[Dict[str, Any]] = Field(..., description="景点列表")
    map_description: str = Field(..., description="地图描述")
    route_suggestion: str = Field(default="", description="路线建议")


# 12. 找洗手间节点
class FindRestroomInput(BaseModel):
    """找洗手间节点的输入"""
    location: str = Field(default="", description="当前位置")
    scenic_spot: str = Field(default="", description="景点名称")


class FindRestroomOutput(BaseModel):
    """找洗手间节点的输出"""
    restrooms: List[Dict[str, Any]] = Field(..., description="洗手间列表")
    nearest: str = Field(default="", description="最近的洗手间")
    tips: str = Field(default="", description="提示信息")


# 13. 地图导览节点
class MapNavigationInput(BaseModel):
    """地图导览节点的输入"""
    start_point: str = Field(default="", description="起点位置")
    end_point: str = Field(default="", description="终点位置")
    navigation_type: str = Field(default="walking", description="导航类型：walking/driving")
    user_input: str = Field(default="", description="用户输入")


class MapNavigationOutput(BaseModel):
    """地图导览节点的输出"""
    route_info: Dict[str, Any] = Field(..., description="路线信息")
    distance: str = Field(default="", description="距离")
    duration: str = Field(default="", description="预计时长")
    navigation_steps: List[Dict[str, Any]] = Field(default_factory=list, description="导航步骤")
    tips: str = Field(default="", description="导航提示")


# 14. 攻略种草节点
class TravelGuideInput(BaseModel):
    """攻略种草节点的输入"""
    scenic_spot: str = Field(default="", description="景点名称")
    guide_type: str = Field(default="recommend", description="攻略类型：recommend/food/photo/tips")
    user_input: str = Field(default="", description="用户输入")


class TravelGuideOutput(BaseModel):
    """攻略种草节点的输出"""
    guide_content: str = Field(..., description="攻略内容")
    recommended_spots: List[str] = Field(default_factory=list, description="推荐景点")
    tips: List[str] = Field(default_factory=list, description="游玩小贴士")
    photo_spots: List[str] = Field(default_factory=list, description="拍照打卡点")


# 15. 翻译助手节点
class TranslationInput(BaseModel):
    """翻译助手节点的输入"""
    text: str = Field(default="", description="待翻译的文本")
    source_lang: str = Field(default="zh", description="源语言：zh/en/ja/ko")
    target_lang: str = Field(default="en", description="目标语言：zh/en/ja/ko")
    user_input: str = Field(default="", description="用户输入")


class TranslationOutput(BaseModel):
    """翻译助手节点的输出"""
    translated_text: str = Field(..., description="翻译结果")
    source_lang: str = Field(default="", description="源语言")
    target_lang: str = Field(default="", description="目标语言")
    pronunciation: str = Field(default="", description="发音提示")
    usage_tips: str = Field(default="", description="使用场景提示")


# 16. 游记文案生成节点
class TravelDiaryInput(BaseModel):
    """游记文案生成节点的输入"""
    scenic_spot: str = Field(default="", description="景点名称")
    style: str = Field(default="xiaohongshu", description="文案风格：xiaohongshu/wechat/douyin")
    user_input: str = Field(default="", description="用户输入")
    user_image: Optional[File] = Field(default=None, description="用户上传的图片")


class TravelDiaryOutput(BaseModel):
    """游记文案生成节点的输出"""
    diary_content: str = Field(..., description="生成的游记文案")
    title: str = Field(default="", description="文案标题")
    tags: List[str] = Field(default_factory=list, description="标签列表")


# 17. AI特效视频节点
class AIVideoInput(BaseModel):
    """AI特效视频节点的输入"""
    scenic_spot: str = Field(default="", description="景点名称")
    video_type: str = Field(default="checkin", description="视频类型：checkin/scenery/story")
    user_input: str = Field(default="", description="用户输入")
    user_image: Optional[File] = Field(default=None, description="用户上传的图片")


class AIVideoOutput(BaseModel):
    """AI特效视频节点的输出"""
    video_url: str = Field(..., description="生成的视频URL")
    video_description: str = Field(default="", description="视频描述")
    duration: str = Field(default="", description="视频时长")
    cover_url: str = Field(default="", description="视频封面URL")


# 18. 游历报告节点
class TravelReportInput(BaseModel):
    """游历报告节点的输入"""
    user_id: str = Field(default="", description="用户ID")
    date_range: str = Field(default="", description="日期范围")
    user_input: str = Field(default="", description="用户输入")


class TravelReportOutput(BaseModel):
    """游历报告节点的输出"""
    report_content: str = Field(..., description="游历报告内容")
    visited_spots: List[str] = Field(default_factory=list, description="已游览景点")
    statistics: Dict[str, Any] = Field(default_factory=dict, description="统计数据")
    suggestions: str = Field(default="", description="后续建议")


# 19. 打卡排名节点
class CheckinRankingInput(BaseModel):
    """打卡排名节点的输入"""
    user_id: str = Field(default="", description="用户ID")
    scenic_spot: str = Field(default="", description="景点名称")
    action: str = Field(default="checkin", description="操作类型：checkin/ranking/achievements")
    user_input: str = Field(default="", description="用户输入")


class CheckinRankingOutput(BaseModel):
    """打卡排名节点的输出"""
    checkin_result: str = Field(..., description="打卡结果")
    ranking_info: Dict[str, Any] = Field(default_factory=dict, description="排名信息")
    achievements: List[str] = Field(default_factory=list, description="成就列表")
    points: int = Field(default=0, description="获得积分")


# 20. 祈福抽签节点
class LuckyDrawInput(BaseModel):
    """祈福抽签节点的输入"""
    draw_type: str = Field(default="fortune", description="抽签类型：fortune/blessing/wish")
    scenic_spot: str = Field(default="", description="景点名称")
    user_input: str = Field(default="", description="用户输入")


class LuckyDrawOutput(BaseModel):
    """祈福抽签节点的输出"""
    draw_result: str = Field(..., description="抽签结果")
    blessing_text: str = Field(default="", description="祝福语")
    lucky_item: str = Field(default="", description="幸运物品")
    tips: str = Field(default="", description="温馨提示")


# 21. 节日活动节点
class FestivalEventInput(BaseModel):
    """节日活动节点的输入"""
    festival: str = Field(default="", description="节日名称")
    action: str = Field(default="query", description="操作类型：query/activity/detail")
    user_input: str = Field(default="", description="用户输入")


class FestivalEventOutput(BaseModel):
    """节日活动节点的输出"""
    event_info: str = Field(..., description="活动信息")
    activities: List[Dict[str, Any]] = Field(default_factory=list, description="活动列表")
    discounts: List[str] = Field(default_factory=list, description="优惠信息")
    time_range: str = Field(default="", description="活动时间")


# 22. 游客反馈节点
class FeedbackInput(BaseModel):
    """游客反馈节点的输入"""
    feedback_type: str = Field(default="suggestion", description="反馈类型：suggestion/complaint/praise")
    feedback_content: str = Field(default="", description="反馈内容")
    scenic_spot: str = Field(default="", description="景点名称")
    user_input: str = Field(default="", description="用户输入")


class FeedbackOutput(BaseModel):
    """游客反馈节点的输出"""
    feedback_id: str = Field(..., description="反馈ID")
    response: str = Field(default="", description="回复内容")
    status: str = Field(default="", description="处理状态")
    thanks_message: str = Field(default="", description="感谢语")


# ==================== 商业化功能节点定义 ====================

# 23. 用户画像节点
class UserProfileInput(BaseModel):
    """用户画像节点的输入"""
    user_id: str = Field(..., description="用户ID")
    user_input: str = Field(default="", description="用户输入")
    behavior_data: Dict[str, Any] = Field(default_factory=dict, description="行为数据")


class UserProfileOutput(BaseModel):
    """用户画像节点的输出"""
    user_profile: Dict[str, Any] = Field(..., description="用户画像数据")
    preference_tags: List[str] = Field(default_factory=list, description="偏好标签")
    travel_history: List[str] = Field(default_factory=list, description="旅游历史")
    recommendation_score: Dict[str, float] = Field(default_factory=dict, description="推荐分数")


# 24. 个性化推荐节点
class PersonalizedRecommendInput(BaseModel):
    """个性化推荐节点的输入"""
    user_id: str = Field(..., description="用户ID")
    user_profile: Dict[str, Any] = Field(default_factory=dict, description="用户画像")
    recommend_type: str = Field(default="scenic", description="推荐类型：scenic/restaurant/hotel/product")
    location: str = Field(default="桐庐", description="位置")


class PersonalizedRecommendOutput(BaseModel):
    """个性化推荐节点的输出"""
    recommendations: List[Dict[str, Any]] = Field(..., description="推荐列表")
    reason: str = Field(..., description="推荐理由")
    match_score: float = Field(default=0.0, description="匹配分数")


# 25. 购票支付节点
class TicketPaymentInput(BaseModel):
    """购票支付节点的输入"""
    user_id: str = Field(default="", description="用户ID")
    scenic_spot: str = Field(default="", description="景点名称")
    ticket_type: str = Field(default="adult", description="票型：adult/student/senior")
    quantity: int = Field(default=1, description="购票数量")
    payment_method: str = Field(default="wechat", description="支付方式：wechat/alipay")
    user_level: str = Field(default="normal", description="会员等级：normal/monthly/yearly/lifetime")


class TicketPaymentOutput(BaseModel):
    """购票支付节点的输出"""
    order_id: str = Field(..., description="订单ID")
    payment_url: str = Field(default="", description="支付链接")
    qr_code: str = Field(default="", description="支付二维码")
    deep_link: str = Field(default="", description="小程序跳转链接")
    amount: float = Field(..., description="支付金额")
    discount_applied: str = Field(default="", description="应用的优惠")
    status: str = Field(..., description="订单状态: pending/demo/success/failed")
    message: str = Field(default="", description="支付提示信息")
    expire_time: str = Field(default="", description="订单过期时间")


# 26. 实时导航节点
class RealtimeNavigationInput(BaseModel):
    """实时导航节点的输入"""
    start_point: str = Field(default="", description="起点位置")
    end_point: str = Field(default="", description="终点位置")
    navigation_type: str = Field(default="walking", description="导航类型：walking/driving/transit")
    user_location: Dict[str, float] = Field(default_factory=dict, description="用户实时位置")


class RealtimeNavigationOutput(BaseModel):
    """实时导航节点的输出"""
    route_info: Dict[str, Any] = Field(..., description="路线信息")
    distance: str = Field(..., description="距离")
    duration: str = Field(..., description="预计时长")
    navigation_steps: List[Dict[str, Any]] = Field(..., description="导航步骤")
    realtime_status: str = Field(default="", description="实时路况")
    alternative_routes: List[Dict[str, Any]] = Field(default_factory=list, description="备选路线")


# 27. 商品推荐节点
class ProductRecommendInput(BaseModel):
    """商品推荐节点的输入"""
    user_id: str = Field(default="", description="用户ID")
    scenic_spot: str = Field(default="", description="景点名称")
    product_type: str = Field(default="all", description="商品类型：all/souvenir/food/ticket/package")
    user_input: str = Field(default="", description="用户输入")


class ProductRecommendOutput(BaseModel):
    """商品推荐节点的输出"""
    products: List[Dict[str, Any]] = Field(..., description="商品列表")
    category: str = Field(default="", description="商品分类")
    promotion_info: str = Field(default="", description="促销信息")
    one_click_add: bool = Field(default=True, description="是否支持一键添加")


# 28. 推广链接节点
class AffiliateLinkInput(BaseModel):
    """推广链接节点的输入"""
    user_id: str = Field(default="", description="用户ID")
    product_id: str = Field(default="", description="商品ID")
    platform: str = Field(default="wechat", description="推广平台：wechat/weibo/douyin")
    commission_rate: float = Field(default=0.1, description="佣金比例")


class AffiliateLinkOutput(BaseModel):
    """推广链接节点的输出"""
    affiliate_link: str = Field(..., description="推广链接")
    short_link: str = Field(default="", description="短链接")
    qr_code: str = Field(default="", description="推广二维码")
    commission_amount: float = Field(default=0.0, description="预计佣金")
    share_text: str = Field(default="", description="分享文案")


# 29. 广告服务节点
class AdServiceInput(BaseModel):
    """广告服务节点的输入"""
    user_id: str = Field(default="", description="用户ID")
    ad_position: str = Field(default="banner", description="广告位：banner/popup/feed/recommend")
    user_profile: Dict[str, Any] = Field(default_factory=dict, description="用户画像")
    location: str = Field(default="桐庐", description="位置")


class AdServiceOutput(BaseModel):
    """广告服务节点的输出"""
    ads: List[Dict[str, Any]] = Field(..., description="广告列表")
    ad_type: str = Field(default="", description="广告类型")
    click_url: str = Field(default="", description="点击链接")
    revenue: float = Field(default=0.0, description="广告收益")


# 30. 会员服务节点
class MembershipInput(BaseModel):
    """会员服务节点的输入"""
    user_id: str = Field(..., description="用户ID")
    action: str = Field(default="query", description="操作：query/upgrade/renew/benefits")
    membership_type: str = Field(default="monthly", description="会员类型：monthly/yearly/lifetime")


class MembershipOutput(BaseModel):
    """会员服务节点的输出"""
    membership_info: Dict[str, Any] = Field(..., description="会员信息")
    benefits: List[str] = Field(default_factory=list, description="会员权益")
    upgrade_options: List[Dict[str, Any]] = Field(default_factory=list, description="升级选项")
    payment_url: str = Field(default="", description="支付链接")


# 31. Redis缓存节点
class RedisCacheInput(BaseModel):
    """Redis缓存节点的输入"""
    cache_key: str = Field(..., description="缓存键")
    cache_value: Dict[str, Any] = Field(default_factory=dict, description="缓存值")
    action: str = Field(default="get", description="操作：get/set/delete")
    expire_time: int = Field(default=3600, description="过期时间（秒）")


class RedisCacheOutput(BaseModel):
    """Redis缓存节点的输出"""
    cache_hit: bool = Field(..., description="是否命中缓存")
    cache_value: Dict[str, Any] = Field(default_factory=dict, description="缓存值")
    message: str = Field(default="", description="操作结果")


# 32. 小程序适配节点
class MiniProgramAdapterInput(BaseModel):
    """小程序适配节点的输入"""
    action: str = Field(default="login", description="操作：login/pay/share/getPhoneNumber")
    user_data: Dict[str, Any] = Field(default_factory=dict, description="用户数据")
    code: str = Field(default="", description="微信登录code")


class MiniProgramAdapterOutput(BaseModel):
    """小程序适配节点的输出"""
    openid: str = Field(default="", description="用户openid")
    session_key: str = Field(default="", description="会话密钥")
    payment_params: Dict[str, Any] = Field(default_factory=dict, description="支付参数")
    share_info: Dict[str, Any] = Field(default_factory=dict, description="分享信息")
    message: str = Field(default="", description="操作结果")
