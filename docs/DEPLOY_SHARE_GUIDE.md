# 🚀 一键部署指南 - 让朋友直接用网址访问

> **目标**：部署到云服务器，生成一个网址，朋友直接打开就能用
> **费用**：约100-200元/月（云服务器）
> **时间**：30分钟

---

## 📋 部署方案对比

| 方案 | 费用 | 优点 | 推荐度 |
|------|------|------|--------|
| **阿里云ECS** | 约100元/月 | 国内访问快，稳定 | ⭐⭐⭐⭐⭐ |
| **腾讯云CVM** | 约100元/月 | 微信生态集成好 | ⭐⭐⭐⭐⭐ |
| **Railway** | 免费起步 | 部署超简单 | ⭐⭐⭐⭐ |
| **Render** | 免费起步 | 自动部署 | ⭐⭐⭐⭐ |
| **Vercel** | 免费 | 前端部署快 | ⭐⭐⭐ |

---

## 🎯 推荐方案：腾讯云（微信生态友好）

### 第一步：购买服务器（10分钟）

1. **打开网址**：https://cloud.tencent.com/act/cps/redirect?redirect=1062

2. **选择配置**：
   - 地域：上海/广州（离用户近）
   - 规格：2核4GB（足够使用）
   - 系统：Ubuntu 22.04
   - 带宽：3Mbps

3. **费用预估**：
   - 新用户优惠：约 50-100元/年
   - 续费：约 100-200元/月

4. **支付并获取**：
   - 公网IP地址
   - 服务器密码（记住！）

---

### 第二步：连接服务器（5分钟）

#### Windows用户：
1. 下载 **PuTTY** 或 **Xshell**
2. 输入服务器公网IP
3. 用户名：`root`
4. 密码：购买时设置的密码

#### Mac用户：
打开终端，输入：
```bash
ssh root@你的服务器IP
# 输入密码
```

---

### 第三步：一键部署（10分钟）

连接到服务器后，复制粘贴以下命令：

```bash
# 更新系统
apt update && apt upgrade -y

# 安装必要软件
apt install -y python3 python3-pip git nginx

# 创建项目目录
mkdir -p /var/www/tonglu-travel
cd /var/www/tonglu-travel

# 上传你的项目代码（方式一：从Git克隆）
# git clone https://github.com/你的用户名/tonglu-travel-assistant.git .

# 或者方式二：使用SCP上传（在本地电脑执行）
# scp -r /你的项目路径/* root@服务器IP:/var/www/tonglu-travel/

# 安装Python依赖
pip3 install -r requirements.txt

# 创建配置文件
cat > .env << 'EOF'
WECHAT_APPID=wxdc29ebdef0db136c
WECHAT_SECRET=0a92bd05a2582e78e8e3d1070d59a070
AMAP_KEY=141a412716fcbf858d01512dd24c33be
SHOUQIANBA_MERCHANT_ID=你的商户号
SHOUQIANBA_APP_ID=你的应用ID
SHOUQIANBA_APP_SECRET=你的应用密钥
EOF

# 测试启动
python3 src/main.py -m http -p 5000
```

---

### 第四步：配置域名（可选，推荐）

#### 4.1 购买域名
- 腾讯云/阿里云购买
- 费用：约10-50元/年

#### 4.2 备案（国内必须）
- 时间：10-20天
- 费用：免费
- 在云服务商后台操作

#### 4.3 配置解析
- 添加A记录指向服务器IP

---

### 第五步：配置HTTPS（推荐）

```bash
# 安装证书工具
apt install -y certbot python3-certbot-nginx

# 申请免费SSL证书（需要域名）
certbot --nginx -d 你的域名

# 自动续期
certbot renew --dry-run
```

---

## 🎉 部署完成后

你的朋友可以通过以下地址访问：

### 测试页面
```
https://你的域名/assets/test-mobile.html
```

### API接口
```
https://你的域名/run
```

### 健康检查
```
https://你的域名/health
```

---

## 💰 费用预估

| 项目 | 费用 |
|------|------|
| 云服务器 | 100-200元/月 |
| 域名 | 10-50元/年 |
| SSL证书 | 免费 |
| **合计** | 约 100-200元/月 |

---

## 🚀 更简单的方案：使用Railway（免费）

如果你不想买服务器，可以用Railway免费部署：

### 步骤：

1. **打开**：https://railway.app

2. **用GitHub登录**

3. **创建新项目**
   - 选择 "Deploy from GitHub repo"
   - 选择你的项目仓库

4. **配置环境变量**
   - 添加 `.env` 中的所有变量

5. **部署**
   - Railway自动部署
   - 生成一个免费域名：`https://xxx.up.railway.app`

6. **分享给朋友**
   ```
   https://你的项目.up.railway.app/assets/test-mobile.html
   ```

---

## 📱 截图示例

部署成功后，发给朋友这个链接：

```
🌲 桐庐旅游百事通 - AI助手

点击链接体验 👇
https://tonglu.example.com/assets/test-mobile.html

功能：
✅ 景点识别与语音讲解
✅ 美食酒店推荐
✅ 行程规划
✅ 购票服务
...
```

---

## ❓ 常见问题

### Q1: 没有域名怎么办？
**A:** 可以先用服务器IP地址访问：
```
http://服务器IP:5000/assets/test-mobile.html
```

### Q2: 朋友打不开怎么办？
**A:** 检查：
1. 服务器安全组是否开放5000端口
2. 服务是否在运行
3. 防火墙设置

### Q3: 如何更新代码？
**A:** 
```bash
cd /var/www/tonglu-travel
git pull
systemctl restart tonglu-travel
```

---

## 🎯 下一步

告诉我你选哪个：

**A. 用腾讯云/阿里云部署**
→ 我提供详细步骤

**B. 用Railway免费部署**
→ 我教你操作

**C. 没有云服务器，想买一个**
→ 我推荐配置

**D. 有其他问题**
→ 告诉我具体情况
