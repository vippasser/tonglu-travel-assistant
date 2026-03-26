# 桐庐旅游百事通 AI 小助手（商业化版本）

## 项目概述
- **名称**: 桐庐旅游百事通
- **功能**: 智能旅游助手，支持景点识别、语音讲解、商业化变现等28项功能
- **版本**: 商业化版本 v2.0
- **平台**: 支持小程序、H5、App多端部署

## 核心功能流程

### 基础服务（19项）✅
1. 景点识别与语音讲解 - 拍照识景点，AI语音讲解
2. 实时天气查询 - 桐庐实时天气预报
3. 美食推荐 - 智能推荐桐庐特色餐厅
4. 酒店推荐 - 根据需求推荐住宿
5. 智能购票 - 景点门票查询与购买
6. 行程规划 - 个性化行程定制
7. AI伴游 - 智能语音导游
8. 景点地图 - 桐庐景点分布导览
9. 找洗手间 - 景区洗手间位置查询
10. 地图导览 - 景点导航服务
11. 攻略种草 - 旅游攻略推荐
12. 翻译助手 - 多语言翻译
13. 游记文案生成 - 支持朋友圈/小红书/抖音风格
14. AI特效视频 - 打卡/风景/故事三种类型
15. 游历报告 - 游览数据统计与总结
16. 打卡排名 - 景点打卡与排行榜
17. 祈福抽签 - 运势签/祈福/许愿互动
18. 节日活动 - 活动查询与优惠推送
19. 游客反馈 - 意见收集与自动回复

### 商业化服务（9项）✅
20. 用户画像分析 - 偏好标签、历史记录、行为分析
21. 个性化推荐 - 基于用户画像的智能推荐
22. 购票支付 - 微信/支付宝支付、订单管理
23. 实时导航 - 路线规划、实时路况、备选路线
24. 商品推荐 - 特产、纪念品、一键添加购物车
25. 推广链接 - 分享赚佣金、多平台推广
26. 广告服务 - 精准投放、多广告位、收益统计
27. 会员订阅 - 多级会员、权益管理、订阅支付
28. 小程序适配 - 微信登录、微信支付、分享功能

## 节点清单

### 基础服务节点
| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| intent_recognition | `nodes/intent_recognition_node.py` | agent | 识别用户意图（28种） | `config/intent_recognition_llm_cfg.json` |
| route_by_intent | `graph.py` | condition | 根据意图路由到不同服务 | - |
| scenic_recognition | `nodes/scenic_recognition_node.py` | agent | 使用多模态模型识别图片中的景点 | `config/scenic_recognition_llm_cfg.json` |
| story_generation | `nodes/story_generation_node.py` | agent | 从知识库检索并生成有趣的景点故事 | `config/story_generation_llm_cfg.json` |
| audio_broadcast | `nodes/audio_broadcast_node.py` | task | 将景点故事转换为语音输出 | - |
| weather_service | `nodes/weather_service_node.py` | task | 查询桐庐实时天气 | - |
| restaurant_recommend | `nodes/restaurant_recommend_node.py` | agent | 推荐桐庐特色餐厅 | `config/restaurant_recommend_llm_cfg.json` |
| hotel_recommend | `nodes/hotel_recommend_node.py` | agent | 推荐桐庐酒店/民宿 | `config/hotel_recommend_llm_cfg.json` |
| ticket_service | `nodes/ticket_service_node.py` | agent | 查询景点门票价格和购票方式 | `config/ticket_service_llm_cfg.json` |
| trip_planning | `nodes/trip_planning_node.py` | agent | 根据用户偏好智能规划行程 | `config/trip_planning_llm_cfg.json` |
| ai_companion | `nodes/ai_companion_node.py` | agent | AI伴游，提供实时语音导览 | `config/ai_companion_llm_cfg.json` |
| scenic_map | `nodes/scenic_map_node.py` | agent | 展示桐庐景点分布 | `config/scenic_map_llm_cfg.json` |
| find_restroom | `nodes/find_restroom_node.py` | agent | 帮助游客找到附近洗手间 | `config/find_restroom_llm_cfg.json` |
| map_navigation | `nodes/map_navigation_node.py` | agent | 提供景点间路线规划 | `config/map_navigation_llm_cfg.json` |
| travel_guide | `nodes/travel_guide_node.py` | agent | 提供旅游攻略和拍照打卡点 | `config/travel_guide_llm_cfg.json` |
| translation | `nodes/translation_node.py` | agent | 提供多语言翻译服务 | `config/translation_llm_cfg.json` |
| travel_diary | `nodes/travel_diary_node.py` | agent | 生成朋友圈、小红书、抖音文案 | `config/travel_diary_llm_cfg.json` |
| ai_video | `nodes/ai_video_node.py` | agent | 生成景点打卡视频创意 | `config/ai_video_llm_cfg.json` |
| travel_report | `nodes/travel_report_node.py` | agent | 生成旅游总结报告 | `config/travel_report_llm_cfg.json` |
| checkin_ranking | `nodes/checkin_ranking_node.py` | agent | 景点打卡、排行榜、成就展示 | `config/checkin_ranking_llm_cfg.json` |
| lucky_draw | `nodes/lucky_draw_node.py` | agent | 祈福抽签、许愿祝福 | `config/lucky_draw_llm_cfg.json` |
| festival_event | `nodes/festival_event_node.py` | agent | 节假日活动推送、优惠信息 | `config/festival_event_llm_cfg.json` |
| feedback | `nodes/feedback_node.py` | agent | 游客反馈收集和处理 | `config/feedback_llm_cfg.json` |

### 商业化服务节点
| 节点名 | 文件位置 | 类型 | 功能描述 | 配置文件 |
|-------|---------|------|---------|---------|
| user_profile | `nodes/user_profile_node.py` | agent | 分析用户行为，构建用户画像 | `config/user_profile_llm_cfg.json` |
| personalized_recommend | `nodes/personalized_recommend_node.py` | agent | 基于用户画像个性化推荐 | `config/personalized_recommend_llm_cfg.json` |
| ticket_payment | `nodes/ticket_payment_node.py` | agent | 处理景点门票购买和支付 | `config/ticket_payment_llm_cfg.json` |
| realtime_navigation | `nodes/realtime_navigation_node.py` | agent | 提供实时导航和路线规划 | `config/realtime_navigation_llm_cfg.json` |
| product_recommend | `nodes/product_recommend_node.py` | agent | 推荐桐庐特产、纪念品 | `config/product_recommend_llm_cfg.json` |
| affiliate_link | `nodes/affiliate_link_node.py` | agent | 生成推广链接，计算佣金 | `config/affiliate_link_llm_cfg.json` |
| ad_service | `nodes/ad_service_node.py` | agent | 提供精准广告投放 | `config/ad_service_llm_cfg.json` |
| membership | `nodes/membership_node.py` | agent | 管理会员等级、权益、订阅 | `config/membership_llm_cfg.json` |
| redis_cache | `nodes/redis_cache_node.py` | task | 提供Redis缓存读写服务 | - |
| mini_program_adapter | `nodes/mini_program_adapter_node.py` | agent | 提供微信小程序功能适配 | `config/mini_program_llm_cfg.json` |

**类型说明**: task(任务节点) / agent(大模型节点) / condition(条件分支)

## 工作流结构

```
用户输入（文本+图片）
    ↓
意图识别 (intent_recognition)
    ↓
意图路由 (route_by_intent)
    ├─ 基础服务分支（19个）
    │   ├─ 景点识别 → 故事生成 → 语音播报 → END
    │   ├─ 天气服务 → END
    │   ├─ 美食推荐 → END
    │   └─ ... (其他基础服务)
    │
    └─ 商业化服务分支（9个）
        ├─ 用户画像 → END
        ├─ 个性化推荐 → END
        ├─ 购票支付 → END
        ├─ 实时导航 → END
        ├─ 商品推荐 → END
        ├─ 推广链接 → END
        ├─ 广告服务 → END
        ├─ 会员服务 → END
        └─ 小程序适配 → END
```

## 技能使用

### 基础服务
- **intent_recognition**: 大语言模型 (doubao-seed-1-8-251228)
- **scenic_recognition**: 多模态大模型 (doubao-seed-1-6-vision-250815)
- **story_generation**: 大语言模型 + 知识库
- **audio_broadcast**: 语音合成 (TTS)
- **weather_service**: Web搜索
- **restaurant_recommend**: 大语言模型 + 知识库
- **hotel_recommend**: 大语言模型 + 知识库
- **ticket_service**: 大语言模型 + 知识库 + Web搜索
- **trip_planning**: 大语言模型 + 知识库
- **ai_companion**: 大语言模型 + 语音合成 + 知识库

### 商业化服务
- **user_profile**: 大语言模型
- **personalized_recommend**: 大语言模型 + 知识库
- **ticket_payment**: 大语言模型 + 支付接口
- **realtime_navigation**: 大语言模型 + 地图API
- **product_recommend**: 大语言模型 + 知识库
- **affiliate_link**: 大语言模型
- **ad_service**: 大语言模型
- **membership**: 大语言模型
- **redis_cache**: Redis
- **mini_program_adapter**: 大语言模型 + 微信API

## 配置文件清单

### 基础服务配置
- `config/intent_recognition_llm_cfg.json` - 意图识别
- `config/scenic_recognition_llm_cfg.json` - 景点识别
- `config/story_generation_llm_cfg.json` - 故事生成
- `config/restaurant_recommend_llm_cfg.json` - 美食推荐
- `config/hotel_recommend_llm_cfg.json` - 酒店推荐
- `config/ticket_service_llm_cfg.json` - 购票服务
- `config/trip_planning_llm_cfg.json` - 行程规划
- `config/ai_companion_llm_cfg.json` - AI伴游
- `config/scenic_map_llm_cfg.json` - 景点地图
- `config/find_restroom_llm_cfg.json` - 找洗手间
- `config/map_navigation_llm_cfg.json` - 地图导览
- `config/travel_guide_llm_cfg.json` - 攻略种草
- `config/translation_llm_cfg.json` - 翻译助手
- `config/travel_diary_llm_cfg.json` - 游记文案
- `config/ai_video_llm_cfg.json` - AI视频
- `config/travel_report_llm_cfg.json` - 游历报告
- `config/checkin_ranking_llm_cfg.json` - 打卡排名
- `config/lucky_draw_llm_cfg.json` - 祈福抽签
- `config/festival_event_llm_cfg.json` - 节日活动
- `config/feedback_llm_cfg.json` - 游客反馈

### 商业化服务配置
- `config/user_profile_llm_cfg.json` - 用户画像
- `config/personalized_recommend_llm_cfg.json` - 个性化推荐
- `config/ticket_payment_llm_cfg.json` - 购票支付
- `config/realtime_navigation_llm_cfg.json` - 实时导航
- `config/product_recommend_llm_cfg.json` - 商品推荐
- `config/affiliate_link_llm_cfg.json` - 推广链接
- `config/ad_service_llm_cfg.json` - 广告服务
- `config/membership_llm_cfg.json` - 会员服务
- `config/mini_program_llm_cfg.json` - 小程序适配

## 变现策略

详见：`docs/MONETIZATION_GUIDE.md`

### 五大变现方式
1. **商品挂载** - 推荐特产纪念品，一键添加购物车，佣金10%-30%
2. **推广链接** - 用户分享赚佣金，平台留存佣金，月收益3000-6000元
3. **广告服务** - 精准广告投放，CPM 30-80元，月收益2.4万元
4. **会员订阅** - 月度29.9元/年度199元/终身399元，月收益6000元
5. **票务佣金** - 门票代购佣金5%-10%，月收益6400-12000元

### 月收入预估
**总计：5.44万-9.3万元/月**
**年化：65万-110万元**

## 技术栈

- **框架**: LangGraph 1.0
- **语言**: Python 3.x
- **大模型**: 豆包系列（Doubao）
- **多模态**: Doubao Vision
- **语音合成**: TTS
- **知识库**: 向量检索
- **缓存**: Redis
- **数据库**: Supabase (PostgreSQL)
- **支付**: 微信支付/支付宝
- **小程序**: 微信小程序

## 部署方式

### 方式一：HTTP服务部署
```bash
bash scripts/http_run.sh -m http -p 5000
```

### 方式二：小程序部署
1. 完成小程序备案
2. 配置微信支付
3. 上传小程序代码
4. 提交审核发布

### 方式三：Docker部署
```bash
docker build -t tonglu-travel .
docker run -p 5000:5000 tonglu-travel
```

## 项目状态

🎉 **全部功能开发完成！** 共计28项功能，涵盖桐庐旅游全方位服务 + 商业化变现能力。

- ✅ 基础服务：19项
- ✅ 商业化服务：9项
- ✅ 性能优化：Redis缓存
- ✅ 小程序适配：微信登录/支付/分享
- ✅ 变现策略：5大变现方式

## 下一步计划

1. 完成小程序备案和发布
2. 对接真实支付系统
3. 接入广告主
4. 准备商品库
5. 启动运营推广

## 文档导航

- **变现策略**: `docs/MONETIZATION_GUIDE.md`
- **状态定义**: `src/graphs/state.py`
- **主图编排**: `src/graphs/graph.py`
- **节点实现**: `src/graphs/nodes/`
- **配置文件**: `config/`
