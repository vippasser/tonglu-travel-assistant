# 商业化功能API配置指南

本文档说明如何配置商业化功能所需的第三方API服务。

## 必需的API配置

### 1. 微信小程序API

**用途**: 小程序登录、支付、分享功能

**配置步骤**:
1. 注册微信小程序账号：https://mp.weixin.qq.com
2. 获取AppID和AppSecret
3. 配置服务器域名白名单
4. 开通微信支付功能

**环境变量**:
```bash
WECHAT_APPID=your_appid
WECHAT_SECRET=your_secret
WECHAT_MCH_ID=your_mch_id  # 商户号
WECHAT_PAY_KEY=your_pay_key  # 支付密钥
```

**代码配置位置**: `src/graphs/nodes/mini_program_adapter_node.py`

---

### 2. 支付服务API

**用途**: 门票购买、会员订阅支付

**选项一：微信支付**
- 申请地址：https://pay.weixin.qq.com
- 需要企业资质
- 支持JSAPI、Native、H5等多种支付方式

**选项二：支付宝**
- 申请地址：https://open.alipay.com
- 需要企业资质
- 支持当面付、手机网站支付等

**环境变量**:
```bash
PAYMENT_PROVIDER=wechat  # 或 alipay
WECHAT_PAY_KEY=your_key
ALIPAY_APP_ID=your_appid
ALIPAY_PRIVATE_KEY=your_private_key
```

**代码配置位置**: `src/graphs/nodes/ticket_payment_node.py`

---

### 3. 地图导航API

**用途**: 实时导航、路线规划

**推荐服务**:
- 高德地图API：https://lbs.amap.com
- 百度地图API：https://lbsyun.baidu.com
- 腾讯地图API：https://lbs.qq.com

**环境变量**:
```bash
MAP_API_PROVIDER=amap  # 或 baidu/tencent
AMAP_KEY=your_amap_key
BAIDU_MAP_KEY=your_baidu_key
TENCENT_MAP_KEY=your_tencent_key
```

**代码配置位置**: `src/graphs/nodes/realtime_navigation_node.py`

---

### 4. 视频生成API

**用途**: AI特效视频生成

**推荐服务**:
- 火山引擎视频生成：https://www.volcengine.com
- 阿里云视频AI：https://www.aliyun.com/product/ai/videen
- 腾讯云视频处理：https://cloud.tencent.com/product/mps

**环境变量**:
```bash
VIDEO_API_PROVIDER=volcengine
VIDEO_API_KEY=your_api_key
VIDEO_API_URL=https://api.volcengine.com/video/generate
```

**代码配置位置**: `src/graphs/nodes/ai_video_node.py`

---

### 5. Redis缓存服务

**用途**: 高频查询缓存、用户会话管理

**安装配置**:
```bash
# 安装Redis
sudo apt-get install redis-server  # Ubuntu
brew install redis  # macOS

# 或使用云服务
# - 阿里云Redis
# - 腾讯云Redis
# - AWS ElastiCache
```

**环境变量**:
```bash
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=your_password  # 可选
```

**代码配置位置**: `src/graphs/nodes/redis_cache_node.py`

---

### 6. 广告服务

**用途**: 精准广告投放、收益统计

**推荐平台**:
- 微信广告
- 字节跳动穿山甲
- 百度联盟

**环境变量**:
```bash
AD_PROVIDER=wechat
AD_APP_ID=your_ad_appid
AD_SECRET=your_ad_secret
```

**代码配置位置**: `src/graphs/nodes/ad_service_node.py`

---

### 7. 商品与佣金系统

**用途**: 商品推荐、推广链接、佣金计算

**配置步骤**:
1. 对接电商平台API（淘宝客、京东联盟、拼多多多多进宝）
2. 配置商品库和佣金规则
3. 设置推广链接生成规则

**环境变量**:
```bash
ECOMMERCE_PROVIDER=taobao
TAOBAO_APP_KEY=your_app_key
TAOBAO_APP_SECRET=your_app_secret
```

**代码配置位置**: 
- `src/graphs/nodes/product_recommend_node.py`
- `src/graphs/nodes/affiliate_link_node.py`

---

## 配置文件示例

创建 `.env` 文件：

```bash
# 微信小程序
WECHAT_APPID=wx1234567890abcdef
WECHAT_SECRET=your_secret_here
WECHAT_MCH_ID=1234567890
WECHAT_PAY_KEY=your_32_char_pay_key_here

# 支付配置
PAYMENT_PROVIDER=wechat

# 地图API
MAP_API_PROVIDER=amap
AMAP_KEY=your_amap_key_here

# 视频生成API
VIDEO_API_PROVIDER=volcengine
VIDEO_API_KEY=your_video_api_key

# Redis配置
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# 广告配置
AD_PROVIDER=wechat
AD_APP_ID=your_ad_appid

# 电商配置
ECOMMERCE_PROVIDER=taobao
TAOBAO_APP_KEY=your_taobao_key
```

---

## 快速开始（开发模式）

如果没有配置真实API，系统会自动降级为演示模式：

1. **小程序适配**: 返回模拟登录状态
2. **支付服务**: 生成演示支付链接
3. **地图导航**: 返回基础路线信息
4. **视频生成**: 返回视频创意描述
5. **Redis缓存**: 使用内存缓存

---

## 生产环境部署

### 步骤1: 申请API密钥
根据上述指南，申请所需的API密钥

### 步骤2: 配置环境变量
将API密钥配置到服务器环境变量中

### 步骤3: 测试API连通性
```bash
# 测试微信API
curl -X POST "https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid=$WECHAT_APPID&secret=$WECHAT_SECRET"

# 测试地图API
curl "https://restapi.amap.com/v3/geocode/geo?key=$AMAP_KEY&address=桐庐"
```

### 步骤4: 重启服务
```bash
bash scripts/http_run.sh -m http -p 5000
```

---

## 成本估算

| 服务 | 费用 | 备注 |
|------|------|------|
| 微信小程序 | 免费 | 认证费300元/年 |
| 微信支付 | 0.6%手续费 | 每笔交易 |
| 高德地图API | 免费额度30万次/天 | 超出按量计费 |
| Redis云服务 | 100-500元/月 | 1G内存 |
| 视频生成API | 按生成次数计费 | 约0.5-2元/次 |
| 服务器 | 500-2000元/月 | 根据配置 |

**预估月成本**: 1000-3000元（初期）

---

## 技术支持

如需接入真实API服务，请联系技术支持团队获取详细的接入文档和SDK。
