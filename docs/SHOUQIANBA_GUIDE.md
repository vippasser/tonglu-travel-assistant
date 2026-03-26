# 收钱吧支付配置指南

> 🎯 适用对象：个人开发者（无需营业执照）
> 💰 费率：0.38% 起
> 📱 支持：微信支付 + 支付宝支付

---

## 📋 一、获取收钱吧配置信息

### 1.1 登录收钱吧商户后台

**网址**：https://www.shouqianba.com

1. 登录你的收钱吧账号
2. 进入「开发者中心」或「API接入」

### 1.2 获取以下信息

| 配置项 | 说明 | 在哪里找到 |
|--------|------|-----------|
| SHOUQIANBA_MERCHANT_ID | 商户号 | 商户后台首页 |
| SHOUQIANBA_APP_ID | 应用ID | 开发者中心 → 我的应用 |
| SHOUQIANBA_APP_SECRET | 应用密钥 | 开发者中心 → 我的应用 → 密钥管理 |

### 1.3 配置回调地址（重要）

在收钱吧后台配置支付回调地址：

```
https://你的域名/api/payment/callback
```

**示例**：
```
https://api.tonglu.com/api/payment/callback
```

---

## 📝 二、填写配置

### 方式一：直接告诉我

把以下信息发给我（我会帮你配置）：

```
商户号: ________________
应用ID: ________________
应用密钥: ________________
```

### 方式二：自己填写

打开项目根目录的 `.env` 文件，找到以下配置项并填写：

```bash
# ==================== 收钱吧支付配置 ====================
# 收钱吧商户号
SHOUQIANBA_MERCHANT_ID=你的商户号

# 收钱吧App ID
SHOUQIANBA_APP_ID=你的应用ID

# 收钱吧App Secret（API密钥）
SHOUQIANBA_APP_SECRET=你的应用密钥

# 支付回调地址（部署后填写）
PAYMENT_CALLBACK_URL=https://你的域名/api/payment/callback
```

---

## 🔧 三、功能说明

### 已集成的支付功能

| 功能 | 说明 |
|------|------|
| ✅ 创建订单 | 生成支付链接和二维码 |
| ✅ 查询订单 | 查询支付状态 |
| ✅ 订单退款 | 支持退款功能 |
| ✅ 微信支付 | 用户扫码支付 |
| ✅ 支付宝支付 | 用户扫码支付 |
| ✅ 小程序跳转 | 直接唤起支付 |

### 支付流程

```
用户选择景点门票
    ↓
系统计算价格
    ↓
调用收钱吧API创建订单
    ↓
返回支付链接/二维码
    ↓
用户扫码支付
    ↓
收钱吧回调通知
    ↓
更新订单状态
```

---

## 🧪 四、测试支付

### 4.1 演示模式（未配置时）

如果还没配置收钱吧，系统会进入演示模式：

```json
{
  "order_id": "TL1234567890ABCDEF",
  "amount": 116.0,
  "status": "demo",
  "message": "【演示模式】收钱吧未配置。订单已生成，金额：116元。",
  "payment_url": "https://demo.tonglu.com/pay/xxx",
  "qr_code": "weixin://demo/pay/xxx"
}
```

### 4.2 真实支付测试

配置完成后，调用购票接口：

**请求**：
```bash
curl -X POST http://localhost:5000/run \
  -H "Content-Type: application/json" \
  -d '{
    "user_input": "我要买2张瑶琳仙境成人票",
    "scenic_spot": "瑶琳仙境",
    "ticket_type": "adult",
    "quantity": 2,
    "payment_method": "wechat"
  }'
```

**响应**：
```json
{
  "order_id": "TL1234567890ABCDEF",
  "amount": 208.8,
  "discount_applied": "会员优惠10%",
  "status": "pending",
  "payment_url": "https://pay.shouqianba.com/xxx",
  "qr_code": "weixin://wxpay/xxx",
  "deep_link": "weixin://...",
  "message": "订单创建成功！请扫码支付..."
}
```

---

## 📱 五、小程序调用示例

### 5.1 小程序端代码

```javascript
// 调用购票接口
async function buyTicket(scenicSpot, ticketType, quantity) {
  try {
    const res = await wx.request({
      url: 'https://你的域名/run',
      method: 'POST',
      data: {
        user_input: `我要买${quantity}张${scenicSpot}${ticketType === 'adult' ? '成人票' : '学生票'}`,
        scenic_spot: scenicSpot,
        ticket_type: ticketType,
        quantity: quantity,
        payment_method: 'wechat'
      }
    })
    
    if (res.data.status === 'pending') {
      // 跳转到支付页面
      wx.navigateTo({
        url: `/pages/pay/pay?order_id=${res.data.order_id}&amount=${res.data.amount}`
      })
    }
  } catch (error) {
    wx.showToast({ title: '请求失败', icon: 'none' })
  }
}
```

### 5.2 支付页面

```javascript
// pages/pay/pay.js
Page({
  data: {
    orderId: '',
    amount: 0,
    qrCode: ''
  },
  
  onLoad(options) {
    this.setData({
      orderId: options.order_id,
      amount: options.amount
    })
  },
  
  // 跳转微信支付
  async payWithWechat() {
    // 如果有deep_link，直接跳转
    // 否则显示二维码让用户扫码
    wx.previewImage({
      urls: [this.data.qrCode]
    })
  }
})
```

---

## 💡 六、常见问题

### Q1: 收钱吧个人可以申请吗？

**A:** 可以！收钱吧支持个人申请，无需营业执照。

### Q2: 费率是多少？

**A:** 
- 微信支付：0.38% 起
- 支付宝支付：0.38% 起
- 比官方支付（0.6%）更便宜

### Q3: 如何查看支付回调？

**A:** 
1. 在收钱吧后台设置回调地址
2. 你的服务器接收支付结果
3. 更新订单状态

### Q4: 支付成功后怎么通知用户？

**A:** 
- 小程序内轮询订单状态
- 或使用微信模板消息通知

### Q5: 如何测试支付？

**A:** 
- 收钱吧提供沙箱环境
- 可以使用沙箱账号测试支付流程

---

## 📞 需要帮助？

如果你有收钱吧的配置信息，直接发给我：
```
商户号: ________________
应用ID: ________________
应用密钥: ________________
```

我会帮你配置好！
