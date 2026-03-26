# 桐庐旅游百事通 AI 小助手

## 项目概述
- **名称**: 桐庐旅游百事通
- **功能**: 智能旅游助手，支持景点识别、语音讲解、天气查询、美食推荐、酒店推荐等功能

## 核心功能流程

### 1. 景点识别与讲解（主要功能）✅
用户上传景区照片 → AI识别景点 → 生成有趣的故事 → 语音播报

### 2. 实时天气查询 ✅
用户询问天气 → AI识别意图 → 搜索实时天气 → 返回天气描述和游玩建议

### 3. 美食推荐 ✅
用户询问美食 → AI识别意图 → 从知识库检索餐厅 → 返回推荐列表和理由

### 4. 酒店推荐 ✅
用户询问住宿 → AI识别意图 → 从知识库检索酒店/民宿 → 返回推荐列表和理由

### 5. 智能购票 ✅
用户询问门票 → AI识别景点 → 查询票价和购票方式 → 返回门票信息和优惠提示

### 6. 行程规划 ✅
用户提供时间和偏好 → AI智能规划 → 生成详细行程 → 提供实用建议

### 7. AI伴游 ✅
用户提问或咨询 → AI像导游一样回答 → 语音播报回复 → 推荐相关景点

### 8. 景点地图 ✅
用户查看景点分布 → AI展示景点列表 → 提供路线建议 → 给出交通指引

### 9. 找洗手间 ✅
用户提供位置 → AI检索附近洗手间 → 返回位置列表 → 提供清晰指引

### 10. 地图导览 ✅
用户提供起点终点 → AI规划路线 → 生成导航步骤 → 提供交通建议

### 11. 攻略种草 ✅
用户查询攻略 → AI检索知识库 → 推荐热门景点 → 提供拍照打卡点

### 12. 翻译助手 ✅
用户输入文本 → AI智能翻译 → 提供发音提示 → 说明使用场景

### 13. 游记文案生成 ✅
用户提供景点 → AI生成文案 → 返回标题标签 → 适合各平台分享

### 14. AI特效视频 ✅
用户提供景点 → AI生成创意 → 视频描述提示 → 支持多种类型

### 15. 游历报告 ✅
用户请求报告 → AI统计数据 → 生成游览总结 → 提供后续建议

### 16. 打卡排名 ✅
用户打卡景点 → 记录游览足迹 → 查看排名成就 → 获得积分奖励

### 17. 祈福抽签 ✅
用户抽签祈福 → AI生成签文 → 提供祝福语 → 趣味互动体验

### 18. 节日活动 ✅
用户查询活动 → AI检索信息 → 推送活动详情 → 提供优惠信息

### 19. 游客反馈 ✅
用户提交反馈 → AI分类处理 → 生成回复内容 → 记录反馈ID

## 节点清单

| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| intent_recognition | `nodes/intent_recognition_node.py` | agent | 识别用户意图（景点识别/天气/美食/酒店/行程规划/AI伴游/景点地图/找洗手间/地图导览/攻略种草/翻译助手等） | - | `config/intent_recognition_llm_cfg.json` |
| route_by_intent | `graph.py` | condition | 根据意图路由到不同服务 | "景点识别"→scenic_recognition, "天气服务"→weather_service, "美食推荐"→restaurant_recommend, "酒店推荐"→hotel_recommend, "购票服务"→ticket_service, "行程规划"→trip_planning, "AI伴游"→ai_companion, "景点地图"→scenic_map, "找洗手间"→find_restroom, "地图导览"→map_navigation, "攻略种草"→travel_guide, "翻译助手"→translation, 其他→END | - |
| scenic_recognition | `nodes/scenic_recognition_node.py` | agent | 使用多模态模型识别图片中的景点 | - | `config/scenic_recognition_llm_cfg.json` |
| story_generation | `nodes/story_generation_node.py` | agent | 从知识库检索并生成有趣的景点故事 | - | `config/story_generation_llm_cfg.json` |
| audio_broadcast | `nodes/audio_broadcast_node.py` | task | 将景点故事转换为语音输出 | - | - |
| weather_service | `nodes/weather_service_node.py` | task | 查询桐庐实时天气，返回天气描述和游玩建议 | - | - |
| restaurant_recommend | `nodes/restaurant_recommend_node.py` | agent | 从知识库检索桐庐特色餐厅，生成推荐列表 | - | `config/restaurant_recommend_llm_cfg.json` |
| hotel_recommend | `nodes/hotel_recommend_node.py` | agent | 从知识库检索桐庐酒店/民宿，生成推荐列表 | - | `config/hotel_recommend_llm_cfg.json` |
| ticket_service | `nodes/ticket_service_node.py` | agent | 查询景点门票价格、购票方式和优惠信息 | - | `config/ticket_service_llm_cfg.json` |
| trip_planning | `nodes/trip_planning_node.py` | agent | 根据用户时间和偏好智能规划桐庐旅游行程 | - | `config/trip_planning_llm_cfg.json` |
| ai_companion | `nodes/ai_companion_node.py` | agent | 像真人导游一样陪伴游客，提供实时语音导览和问答 | - | `config/ai_companion_llm_cfg.json` |
| scenic_map | `nodes/scenic_map_node.py` | agent | 展示桐庐景点分布，提供游玩路线建议 | - | `config/scenic_map_llm_cfg.json` |
| find_restroom | `nodes/find_restroom_node.py` | agent | 帮助游客找到附近的洗手间位置 | - | `config/find_restroom_llm_cfg.json` |
| map_navigation | `nodes/map_navigation_node.py` | agent | 提供景点间的路线规划和导航服务 | - | `config/map_navigation_llm_cfg.json` |
| travel_guide | `nodes/travel_guide_node.py` | agent | 提供旅游攻略、热门推荐、拍照打卡点 | - | `config/travel_guide_llm_cfg.json` |
| translation | `nodes/translation_node.py` | agent | 提供中英日韩多语言翻译服务 | - | `config/translation_llm_cfg.json` |
| travel_diary | `nodes/travel_diary_node.py` | agent | 生成朋友圈、小红书、抖音等平台的游记文案 | - | `config/travel_diary_llm_cfg.json` |
| ai_video | `nodes/ai_video_node.py` | agent | 生成景点打卡视频、风景视频、故事视频等 | - | `config/ai_video_llm_cfg.json` |
| travel_report | `nodes/travel_report_node.py` | agent | 根据游览记录生成旅游总结报告 | - | `config/travel_report_llm_cfg.json` |
| checkin_ranking | `nodes/checkin_ranking_node.py` | agent | 景点打卡、排行榜查询、成就展示 | - | `config/checkin_ranking_llm_cfg.json` |
| lucky_draw | `nodes/lucky_draw_node.py` | agent | 祈福抽签、许愿祝福等趣味互动 | - | `config/lucky_draw_llm_cfg.json` |
| festival_event | `nodes/festival_event_node.py` | agent | 节假日活动推送、优惠信息 | - | `config/festival_event_llm_cfg.json` |
| feedback | `nodes/feedback_node.py` | agent | 游客反馈收集和处理 | - | `config/feedback_llm_cfg.json` |

**类型说明**: task(任务节点) / agent(大模型节点) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 工作流结构

```
用户输入（文本+图片）
    ↓
意图识别 (intent_recognition)
    ↓
意图路由 (route_by_intent)
    ├─ 景点识别 → 景点识别 (scenic_recognition) → 故事生成 (story_generation) → 语音播报 (audio_broadcast) → END
    ├─ 天气服务 → 天气查询 (weather_service) → END
    ├─ 美食推荐 → 美食推荐 (restaurant_recommend) → END
    ├─ 酒店推荐 → 酒店推荐 (hotel_recommend) → END
    ├─ 购票服务 → 购票服务 (ticket_service) → END
    ├─ 行程规划 → 行程规划 (trip_planning) → END
    ├─ AI伴游 → AI伴游 (ai_companion) → END
    ├─ 景点地图 → 景点地图 (scenic_map) → END
    ├─ 找洗手间 → 找洗手间 (find_restroom) → END
    ├─ 地图导览 → 地图导览 (map_navigation) → END
    ├─ 攻略种草 → 攻略种草 (travel_guide) → END
    ├─ 翻译助手 → 翻译助手 (translation) → END
    ├─ 游记文案 → 游记文案 (travel_diary) → END
    ├─ AI视频 → AI视频 (ai_video) → END
    ├─ 游历报告 → 游历报告 (travel_report) → END
    ├─ 打卡排名 → 打卡排名 (checkin_ranking) → END
    ├─ 祈福抽签 → 祈福抽签 (lucky_draw) → END
    ├─ 节日活动 → 节日活动 (festival_event) → END
    ├─ 游客反馈 → 游客反馈 (feedback) → END
    └─ 其他服务 → END
```

## 技能使用

- **intent_recognition**: 大语言模型 (doubao-seed-1-8-251228)
- **scenic_recognition**: 多模态大模型 (doubao-seed-1-6-vision-250815)
- **story_generation**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **audio_broadcast**: 语音合成 (TTS - zh_female_vv_uranus_bigtts)
- **weather_service**: Web搜索 (获取实时天气数据)
- **restaurant_recommend**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **hotel_recommend**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **ticket_service**: 大语言模型 (doubao-seed-1-8-251228) + 知识库 + Web搜索
- **trip_planning**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **ai_companion**: 大语言模型 (doubao-seed-1-8-251228) + 语音合成 (TTS) + 知识库
- **scenic_map**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **find_restroom**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **map_navigation**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **travel_guide**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **translation**: 大语言模型 (doubao-seed-1-8-251228)
- **travel_diary**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **ai_video**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **travel_report**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **checkin_ranking**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **lucky_draw**: 大语言模型 (doubao-seed-1-8-251228)
- **festival_event**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **feedback**: 大语言模型 (doubao-seed-1-8-251228)
- **restaurant_recommend**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **hotel_recommend**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **ticket_service**: 大语言模型 (doubao-seed-1-8-251228) + 知识库 + Web搜索
- **trip_planning**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **ai_companion**: 大语言模型 (doubao-seed-1-8-251228) + 语音合成 (TTS) + 知识库
- **scenic_map**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **find_restroom**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **map_navigation**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **travel_guide**: 大语言模型 (doubao-seed-1-8-251228) + 知识库
- **translation**: 大语言模型 (doubao-seed-1-8-251228)

## 配置文件说明

### intent_recognition_llm_cfg.json
- **用途**: 意图识别节点配置
- **模型**: doubao-seed-1-8-251228
- **温度**: 0.3 (低创造性，高准确性)
- **功能**: 识别用户意图类型

### scenic_recognition_llm_cfg.json
- **用途**: 景点识别节点配置
- **模型**: doubao-seed-1-6-vision-250815 (多模态)
- **温度**: 0.3 (低创造性，高准确性)
- **功能**: 识别图片中的桐庐景点

### story_generation_llm_cfg.json
- **用途**: 故事生成节点配置
- **模型**: doubao-seed-1-8-251228
- **温度**: 0.8 (高创造性)
- **功能**: 生成轻松有趣的景点故事

## 知识库使用

景点故事生成节点会从知识库中检索相关景点信息：
- 搜索关键词：景点名称 + 桐庐 + 景点介绍 + 历史故事
- Top-K: 3
- 最小相似度: 0.3

## 数据流

### 输入 (GraphInput)
- `user_input`: 用户输入的文本或问题
- `user_image`: 用户上传的图片（可选）
- `user_audio`: 用户上传的音频（可选）

### 输出 (GraphOutput)
- `intent`: 识别出的用户意图
- `scenic_spot_name`: 识别出的景点名称
- `spot_story`: 生成的景点故事
- `story_audio_url`: 故事音频URL
- `story_audio_size`: 音频文件大小（字节）
- `weather_description`: 天气描述
- `restaurant_list`: 推荐餐厅列表
- `hotel_list`: 推荐酒店列表
- `ticket_info`: 门票信息
- `function_response`: 其他功能的响应结果
- `error_message`: 错误信息

## 后续开发计划

### 第一阶段（已完成）✅
✅ 景点识别与语音讲解核心功能
✅ 实时天气查询功能
✅ 美食推荐功能
✅ 酒店推荐功能
✅ 智能购票功能
✅ 行程规划功能
✅ AI伴游功能
✅ 景点地图功能
✅ 找洗手间功能
✅ 地图导览功能
✅ 攻略种草功能
✅ 翻译助手功能

### 第二阶段（已完成）✅
✅ 游记文案生成功能
✅ AI特效视频功能
✅ 游历报告功能
✅ 打卡排名功能
✅ 祈福抽签功能
✅ 节日活动功能
✅ 游客反馈功能

### 项目状态
🎉 **全部功能开发完成！** 共计19项功能，涵盖桐庐旅游全方位服务。

## 技术栈

- **框架**: LangGraph 1.0
- **语言**: Python 3.x
- **大模型**: 豆包系列（Doubao）
- **多模态**: Doubao Vision
- **语音合成**: TTS
- **知识库**: 向量检索

## 注意事项

1. 所有景点资料需要导入知识库
2. 美食餐厅资料需要导入知识库（使用 tonglu_restaurant 数据集）
3. 酒店民宿资料需要导入知识库（使用 tonglu_hotel 数据集）

## 数据管理指南

### 导入餐厅资料到知识库

使用命令行工具导入：

```bash
coze-coding-ai knowledge add \
  --dataset tonglu_restaurant \
  --content "餐厅名称：红灯笼土菜馆
位置：桐庐县瑶琳镇红灯笼外婆家景区内
特色菜：桐庐三宝、农家土鸡、富春江虾
人均：80-100元
营业时间：11:00-21:00
简介：本地人气餐厅，主打桐庐特色菜，食材新鲜，口味地道"
```

### 导入酒店资料到知识库

使用命令行工具导入：

```bash
coze-coding-ai knowledge add \
  --dataset tonglu_hotel \
  --content "酒店名称：桐庐开元名都大酒店
类型：星级酒店
位置：桐庐县城中心
价格：300-600元/晚
设施：恒温泳池、自助餐厅、商务会议室
简介：县城地标酒店，交通便利，服务完善"
```

### 批量导入示例

创建JSON文件后使用脚本导入：

```python
import json
from coze_coding_dev_sdk import KnowledgeClient, KnowledgeDocument, DataSourceType

client = KnowledgeClient()

restaurants = [
    {
        "name": "红灯笼土菜馆",
        "location": "桐庐县瑶琳镇",
        "specialty": "桐庐三宝、农家土鸡",
        "price": "80-100元",
        "description": "本地人气餐厅"
    },
    # ... 更多餐厅
]

for r in restaurants:
    doc = KnowledgeDocument(
        source=DataSourceType.TEXT,
        raw_data=f"""
        餐厅名称：{r['name']}
        位置：{r['location']}
        特色菜：{r['specialty']}
        人均：{r['price']}
        简介：{r['description']}
        """
    )
    client.add_documents([doc], table_name="tonglu_restaurant")
```
2. 配置文件必须使用真实的model_id
3. 节点函数签名严格遵循规范：`(state: NodeInput, config: RunnableConfig, runtime: Runtime[Context]) -> NodeOutput`
4. 多模态节点使用 `doubao-seed-1-6-vision-250815` 模型
5. 文本生成节点使用 `doubao-seed-1-8-251228` 模型
