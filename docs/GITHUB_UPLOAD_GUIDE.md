# 🚀 GitHub上传 + Railway部署完整指南

> **目标**：上传代码到GitHub，然后免费部署到Railway
> **时间**：10分钟
> **费用**：免费

---

## 第一步：创建GitHub仓库（2分钟）

### 1.1 登录GitHub

打开：https://github.com/login

输入你的用户名和密码登录

### 1.2 创建新仓库

1. 点击右上角的 **"+"** 号
2. 选择 **"New repository"**

或者直接访问：https://github.com/new

### 1.3 填写仓库信息

```
Repository name: tonglu-travel-assistant
Description: 桐庐旅游百事通 - AI智能旅游助手
Visibility: ✅ Public（公开，可以部署到Railway）

⚠️ 重要：不要勾选以下选项（因为本地已有代码）：
[ ] Add a README file
[ ] Add .gitignore
[ ] Choose a license
```

### 1.4 点击 "Create repository"

---

## 第二步：获取仓库地址

创建成功后，你会看到类似这样的页面：

```
Quick setup — if you've done this kind of thing before

https://github.com/你的用户名/tonglu-travel-assistant.git

or

git@github.com:你的用户名/tonglu-travel-assistant.git
```

复制 HTTPS 地址，类似：
```
https://github.com/你的用户名/tonglu-travel-assistant.git
```

---

## 第三步：上传代码（3分钟）

### 3.1 在电脑上打开终端

**Windows**：打开 Git Bash 或 PowerShell
**Mac**：打开终端

### 3.2 进入项目目录

```bash
cd /你的项目路径
```

例如：
```bash
cd /Users/xxx/tonglu-travel
# 或 Windows
cd C:\Users\xxx\tonglu-travel
```

### 3.3 初始化Git（如果还没有）

```bash
git init
```

### 3.4 配置Git用户信息（首次使用需要）

```bash
git config --global user.name "你的GitHub用户名"
git config --global user.email "你的GitHub邮箱"
```

### 3.5 添加所有文件

```bash
git add .
```

### 3.6 提交代码

```bash
git commit -m "桐庐旅游百事通 - 初始版本"
```

### 3.7 关联远程仓库

```bash
git remote add origin https://github.com/你的用户名/tonglu-travel-assistant.git
```

### 3.8 推送代码

```bash
git branch -M main
git push -u origin main
```

### 3.9 登录GitHub验证

如果提示输入用户名和密码：
- Username：你的GitHub用户名
- Password：需要使用 Personal Access Token（见下方说明）

---

## 🔑 如果需要 Personal Access Token

### 创建Token：

1. 打开：https://github.com/settings/tokens
2. 点击 **"Generate new token (classic)"**
3. 填写：
   - Note: `tonglu-travel`
   - Expiration: `No expiration`
   - 勾选：`repo`（所有repo相关选项）
4. 点击 **"Generate token"**
5. **复制Token**（只显示一次，务必保存！）

### 使用Token推送：

```bash
git push -u origin main
# Username: 你的用户名
# Password: 粘贴你的Token
```

---

## 第四步：验证上传成功

1. 打开你的仓库：https://github.com/你的用户名/tonglu-travel-assistant
2. 应该能看到所有代码文件 ✅

---

## 第五步：部署到Railway（5分钟）

### 5.1 登录Railway

打开：https://railway.app

点击 **"Login with GitHub"**

### 5.2 创建新项目

1. 点击 **"Start a New Project"**
2. 选择 **"Deploy from GitHub repo"**
3. 授权Railway访问你的GitHub
4. 选择 `tonglu-travel-assistant` 仓库

### 5.3 配置环境变量

点击 **"Variables"** 标签，添加以下变量：

```
WECHAT_APPID=wxdc29ebdef0db136c
WECHAT_SECRET=0a92bd05a2582e78e8e3d1070d59a070
AMAP_KEY=141a412716fcbf858d01512dd24c33be
SHOUQIANBA_MERCHANT_ID=你的收钱吧商户号
SHOUQIANBA_APP_ID=你的收钱吧应用ID
SHOUQIANBA_APP_SECRET=你的收钱吧密钥
```

### 5.4 配置启动命令

点击 **"Settings"** 标签：

- **Start Command**: `python src/main.py -m http -p $PORT`

### 5.5 部署

点击 **"Deploy"** 按钮

等待几分钟，看到 ✅ 表示部署成功！

---

## 第六步：获取访问地址

### 6.1 生成域名

1. 点击 **"Settings"**
2. 找到 **"Domains"**
3. 点击 **"Generate Domain"**

Railway会生成一个免费域名，如：
```
https://tonglu-travel-assistant-production.up.railway.app
```

### 6.2 测试访问

在浏览器打开：
```
https://你的域名/health
```

看到 `{"status": "ok"}` 就成功了！

---

## 🎉 分享给朋友

### 测试页面：
```
https://你的域名/assets/test-mobile.html
```

### 完整分享文案：
```
🌲 桐庐旅游百事通 - AI智能助手

点击链接体验 👇
https://你的域名/assets/test-mobile.html

功能亮点：
✅ 景点识别与语音讲解
✅ 实时天气查询
✅ 美食酒店推荐
✅ 智能行程规划
✅ 门票购买服务
✅ 会员专属权益

由 AI 驱动，让你的桐庐之旅更精彩！
```

---

## ❓ 常见问题

### Q1: git push 报错 "fatal: 'origin' already exists"

**解决**：
```bash
git remote remove origin
git remote add origin https://github.com/你的用户名/tonglu-travel-assistant.git
git push -u origin main
```

### Q2: Railway部署失败

**解决**：
1. 检查 `requirements.txt` 是否存在
2. 检查环境变量是否配置正确
3. 查看 Railway 的 Deploy Logs

### Q3: 打开网页显示404

**解决**：
1. 检查服务是否启动
2. 检查域名是否生成
3. 等待几分钟让服务完全启动

---

## 📞 需要帮助？

遇到问题告诉我：
1. 在哪一步卡住了
2. 错误信息是什么
3. 截图

我来帮你解决！
