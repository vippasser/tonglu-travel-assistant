# 桐庐旅游百事通 - 零基础部署指南

> 🎯 **目标**：从零开始，一步步教你部署桐庐旅游百事通小程序
> ⏱️ **预计时间**：2-3小时（不含审核等待时间）
> 💰 **预估成本**：前期约500元（服务器+域名+认证）

---

## 📋 目录

- [第一步：准备工作](#第一步准备工作)
- [第二步：下载项目代码](#第二步下载项目代码)
- [第三步：安装Python环境](#第三步安装python环境)
- [第四步：安装项目依赖](#第四步安装项目依赖)
- [第五步：申请微信小程序](#第五步申请微信小程序)
- [第六步：申请地图API](#第六步申请地图api)
- [第七步：配置环境变量](#第七步配置环境变量)
- [第八步：本地测试运行](#第八步本地测试运行)
- [第九步：购买服务器](#第九步购买服务器)
- [第十步：服务器部署](#第十步服务器部署)
- [第十一步：小程序前端开发](#第十一步小程序前端开发)
- [第十二步：提交审核发布](#第十二步提交审核发布)
- [常见问题解答](#常见问题解答)

---

## 第一步：准备工作

### 1.1 需要准备的材料

| 材料 | 用途 | 获取方式 | 费用 |
|------|------|----------|------|
| 手机号 | 注册各种账号 | 自己的手机 | 免费 |
| 邮箱 | 注册微信小程序 | QQ邮箱/163邮箱等 | 免费 |
| 身份证 | 实名认证 | 本人身份证 | 免费 |
| 营业执照（可选） | 企业认证 | 工商局办理 | 免费/几百元 |
| 银行卡 | 微信支付开通 | 本人银行卡 | 免费 |

### 1.2 需要下载的软件

#### Windows用户：
1. **Python 3.10+**
   - 下载地址：https://www.python.org/downloads/
   - 选择 Python 3.10 或更高版本
   - 安装时勾选 "Add Python to PATH"

2. **Git**
   - 下载地址：https://git-scm.com/download/win
   - 一路点击"Next"安装即可

3. **VS Code（代码编辑器）**
   - 下载地址：https://code.visualstudio.com/
   - 建议安装，方便查看和编辑代码

#### Mac用户：
打开"终端"应用，输入以下命令：
```bash
# 安装Homebrew（Mac软件包管理器）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装Python
brew install python@3.10

# 安装Git
brew install git
```

---

## 第二步：下载项目代码

### 方式一：如果你已经在使用这个项目
项目代码已经在你的工作目录中，跳过此步骤。

### 方式二：从零开始下载

#### Windows：
1. 打开"命令提示符"（按Win+R，输入cmd，回车）
2. 输入以下命令：
```bash
# 进入D盘（可选，建议在D盘操作）
d:

# 创建项目文件夹
mkdir tonglu-travel
cd tonglu-travel

# 下载项目代码（如果是从Git仓库下载）
git clone https://github.com/your-username/tonglu-travel-assistant.git
```

#### Mac：
1. 打开"终端"
2. 输入以下命令：
```bash
# 创建项目文件夹
mkdir ~/tonglu-travel
cd ~/tonglu-travel

# 下载项目代码
git clone https://github.com/your-username/tonglu-travel-assistant.git
```

---

## 第三步：安装Python环境

### 3.1 检查Python是否安装成功

打开命令提示符/终端，输入：
```bash
python --version
```

如果显示 `Python 3.10.x` 或更高版本，说明安装成功。

### 3.2 创建虚拟环境（推荐）

```bash
# 进入项目目录
cd tonglu-travel-assistant

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows：
venv\Scripts\activate

# Mac：
source venv/bin/activate
```

激活成功后，命令行前面会显示 `(venv)`。

---

## 第四步：安装项目依赖

### 4.1 安装依赖包

```bash
# 确保虚拟环境已激活（命令行前面有(venv)）
# 安装项目所需的所有依赖包
pip install -r requirements.txt
```

这个过程需要几分钟，耐心等待。

### 4.2 验证安装

```bash
# 检查是否安装成功
pip list
```

应该能看到类似以下的包：
```
langgraph
pydantic
fastapi
uvicorn
...
```

---

## 第五步：申请微信小程序

### 5.1 注册小程序账号

1. **打开网址**：https://mp.weixin.qq.com

2. **点击"立即注册"**
   - 选择账号类型：小程序
   - 填写邮箱、密码
   - 邮箱激活

3. **信息登记**
   - 主体类型：个人/企业
   - 个人：只需身份证
   - 企业：需要营业执照

4. **管理员扫码验证**
   - 用微信扫码
   - 确认身份

### 5.2 获取小程序信息

注册完成后，登录小程序后台：

1. **获取AppID**
   - 左侧菜单：开发 → 开发管理 → 开发设置
   - 复制 AppID（类似：wx1234567890abcdef）

2. **获取AppSecret**
   - 同一页面，点击 AppSecret 旁边的"生成"
   - 需要管理员扫码确认
   - 复制 AppSecret（只显示一次，务必保存！）

3. **配置服务器域名**
   - 开发 → 开发管理 → 开发设置 → 服务器域名
   - 点击"修改"
   - 添加你的服务器域名（部署后填写）

### 5.3 企业认证（可选但推荐）

如果需要开通支付功能：
1. 左侧菜单：设置 → 基本设置 → 微信认证
2. 点击"开通"
3. 填写企业信息
4. 支付认证费用：300元/年
5. 等待审核（1-5个工作日）

---

## 第六步：申请地图API

推荐使用高德地图（免费额度大）

### 6.1 注册高德开放平台

1. 打开网址：https://lbs.amap.com
2. 点击"注册"
3. 手机号注册并登录

### 6.2 创建应用

1. 控制台 → 应用管理 → 我的应用
2. 点击"创建新应用"
3. 填写信息：
   - 应用名称：桐庐旅游百事通
   - 应用类型：出行/旅游
4. 点击"创建"

### 6.3 添加Key

1. 在应用详情页，点击"添加Key"
2. 填写信息：
   - Key名称：小程序Key
   - 服务平台：微信小程序
   - 填写小程序的AppID
3. 点击"提交"
4. 复制生成的Key（类似：a1b2c3d4e5f6g7h8）

---

## 第七步：配置环境变量

### 7.1 创建配置文件

在项目根目录创建 `.env` 文件：

```bash
# Windows：用记事本或VS Code创建
# Mac：用终端创建
touch .env
```

### 7.2 填写配置内容

打开 `.env` 文件，复制以下内容并修改：

```bash
# ==================== 必需配置 ====================

# 微信小程序配置（从第五步获取）
WECHAT_APPID=wx你的AppID
WECHAT_SECRET=你的AppSecret

# 高德地图API（从第六步获取）
AMAP_KEY=你的高德Key

# ==================== 可选配置 ====================

# 微信支付配置（开通支付后填写）
WECHAT_MCH_ID=你的商户号
WECHAT_PAY_KEY=你的支付密钥

# Redis配置（使用云服务时填写）
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# 项目工作目录（自动设置，无需修改）
COZE_WORKSPACE_PATH=/path/to/your/project
```

### 7.3 重要提示

⚠️ **.env 文件包含敏感信息，绝对不要上传到公开仓库！**

确保 `.gitignore` 文件中包含：
```
.env
*.pyc
__pycache__/
venv/
```

---

## 第八步：本地测试运行

### 8.1 启动开发服务器

```bash
# 确保虚拟环境已激活
# 确保在项目根目录

# 启动HTTP服务
bash scripts/http_run.sh -m http -p 5000

# 或者使用Python直接运行
python src/main.py -m http -p 5000
```

### 8.2 测试接口

打开浏览器，访问：
```
http://localhost:5000/health
```

如果看到：
```json
{
  "status": "ok",
  "message": "Service is running"
}
```

说明服务启动成功！

### 8.3 测试对话功能

使用 Postman 或类似工具，发送POST请求：

**URL**: `http://localhost:5000/run`

**Body**（JSON格式）:
```json
{
  "user_input": "桐庐有什么好玩的景点？"
}
```

**预期响应**:
```json
{
  "intent": "travel_guide",
  "function_response": "桐庐有很多著名景点...",
  "error_message": ""
}
```

---

## 第九步：购买服务器

### 9.1 选择云服务商

推荐选择：
- **阿里云**：https://www.aliyun.com
- **腾讯云**：https://cloud.tencent.com
- **华为云**：https://www.huaweicloud.com

### 9.2 服务器配置建议

| 配置项 | 推荐值 | 说明 |
|--------|--------|------|
| CPU | 2核 | 足够使用 |
| 内存 | 4GB | 推荐配置 |
| 存储 | 40GB | 足够使用 |
| 带宽 | 3Mbps | 可按需调整 |
| 系统 | Ubuntu 22.04 | 推荐系统 |
| 地域 | 杭州/上海 | 离用户近 |

**预估费用**：约100-200元/月

### 9.3 购买流程（以阿里云为例）

1. 登录阿里云官网
2. 产品 → 云服务器ECS
3. 点击"立即购买"
4. 选择配置：
   - 付费模式：按量付费（先测试）或包年包月（更便宜）
   - 地域：华东1（杭州）
   - 实例规格：2核4GB
   - 镜像：Ubuntu 22.04 64位
   - 存储：40GB高效云盘
   - 网络：专有网络，分配公网IP
   - 带宽：按固定带宽，3Mbps
5. 设置密码（记住这个密码）
6. 确认订单并支付

### 9.4 连接服务器

#### Windows用户：
1. 下载SSH工具：PuTTY 或 Xshell
2. 输入服务器公网IP地址
3. 用户名：root
4. 密码：购买时设置的密码

#### Mac用户：
打开终端，输入：
```bash
ssh root@你的服务器IP
# 输入密码
```

---

## 第十步：服务器部署

### 10.1 安装环境

连接到服务器后，执行：

```bash
# 更新系统
apt update && apt upgrade -y

# 安装Python 3.10
apt install python3.10 python3-pip -y

# 安装Nginx（反向代理）
apt install nginx -y

# 安装Redis（缓存服务）
apt install redis-server -y
systemctl start redis
systemctl enable redis
```

### 10.2 上传项目代码

#### 方式一：使用Git（推荐）
```bash
# 在服务器上
cd /var/www
git clone https://github.com/your-username/tonglu-travel-assistant.git
cd tonglu-travel-assistant
```

#### 方式二：使用SFTP上传
1. 下载FileZilla：https://filezilla-project.org
2. 连接服务器（使用SSH相同的信息）
3. 将本地项目文件夹拖到服务器 `/var/www/` 目录

### 10.3 安装项目依赖

```bash
cd /var/www/tonglu-travel-assistant

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 10.4 配置环境变量

```bash
# 创建.env文件
nano .env

# 粘贴你的配置内容（同第七步）
# Ctrl+O 保存，Ctrl+X 退出
```

### 10.5 使用Gunicorn部署

```bash
# 安装Gunicorn
pip install gunicorn

# 测试运行
gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:5000
```

### 10.6 配置Systemd服务

创建服务文件：
```bash
nano /etc/systemd/system/tonglu-travel.service
```

写入以下内容：
```ini
[Unit]
Description=Tonglu Travel Assistant API
After=network.target

[Service]
User=root
WorkingDirectory=/var/www/tonglu-travel-assistant
Environment="PATH=/var/www/tonglu-travel-assistant/venv/bin"
ExecStart=/var/www/tonglu-travel-assistant/venv/bin/gunicorn src.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:5000
Restart=always

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
systemctl daemon-reload
systemctl start tonglu-travel
systemctl enable tonglu-travel

# 检查状态
systemctl status tonglu-travel
```

### 10.7 配置Nginx反向代理

```bash
nano /etc/nginx/sites-available/tonglu-travel
```

写入：
```nginx
server {
    listen 80;
    server_name 你的域名或IP;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

启用配置：
```bash
ln -s /etc/nginx/sites-available/tonglu-travel /etc/nginx/sites-enabled/
nginx -t  # 测试配置
systemctl restart nginx
```

### 10.8 配置HTTPS（推荐）

```bash
# 安装Certbot
apt install certbot python3-certbot-nginx -y

# 获取SSL证书（需要域名）
certbot --nginx -d 你的域名

# 自动续期
certbot renew --dry-run
```

---

## 第十一步：小程序前端开发

### 11.1 下载微信开发者工具

1. 打开：https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html
2. 下载对应系统版本
3. 安装并登录（使用小程序管理员微信扫码）

### 11.2 创建小程序项目

1. 打开微信开发者工具
2. 点击"+"创建新项目
3. 填写信息：
   - 项目名称：桐庐旅游百事通
   - 目录：选择一个空文件夹
   - AppID：填写你的小程序AppID
   - 开发模式：小程序
   - 后端服务：不使用云服务

### 11.3 编写小程序代码

创建基础文件结构：

**app.json**（全局配置）
```json
{
  "pages": [
    "pages/index/index",
    "pages/chat/chat",
    "pages/scenic/scenic",
    "pages/my/my"
  ],
  "window": {
    "backgroundTextStyle": "light",
    "navigationBarBackgroundColor": "#4CAF50",
    "navigationBarTitleText": "桐庐旅游百事通",
    "navigationBarTextStyle": "white"
  },
  "tabBar": {
    "color": "#666666",
    "selectedColor": "#4CAF50",
    "list": [
      {
        "pagePath": "pages/index/index",
        "text": "首页",
        "iconPath": "images/home.png",
        "selectedIconPath": "images/home-active.png"
      },
      {
        "pagePath": "pages/chat/chat",
        "text": "助手",
        "iconPath": "images/chat.png",
        "selectedIconPath": "images/chat-active.png"
      },
      {
        "pagePath": "pages/my/my",
        "text": "我的",
        "iconPath": "images/my.png",
        "selectedIconPath": "images/my-active.png"
      }
    ]
  }
}
```

**pages/index/index.js**（首页）
```javascript
Page({
  data: {
    functions: [
      { id: 'scenic', name: '景点识别', icon: '🏞️' },
      { id: 'weather', name: '天气查询', icon: '🌤️' },
      { id: 'restaurant', name: '美食推荐', icon: '🍜' },
      { id: 'hotel', name: '酒店推荐', icon: '🏨' },
      { id: 'ticket', name: '购票服务', icon: '🎫' },
      { id: 'plan', name: '行程规划', icon: '🗺️' }
    ]
  },
  
  onFunctionTap(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({
      url: `/pages/chat/chat?type=${id}`
    })
  }
})
```

**pages/index/index.wxml**（首页视图）
```xml
<view class="container">
  <view class="banner">
    <text class="title">桐庐旅游百事通</text>
    <text class="subtitle">AI智能旅游助手</text>
  </view>
  
  <view class="function-grid">
    <view 
      class="function-item" 
      wx:for="{{functions}}" 
      wx:key="id"
      data-id="{{item.id}}"
      bindtap="onFunctionTap"
    >
      <text class="icon">{{item.icon}}</text>
      <text class="name">{{item.name}}</text>
    </view>
  </view>
</view>
```

**pages/chat/chat.js**（对话页）
```javascript
Page({
  data: {
    messages: [],
    inputValue: ''
  },
  
  // 发送消息
  async sendMessage() {
    const { inputValue, messages } = this.data
    if (!inputValue.trim()) return
    
    // 添加用户消息
    this.setData({
      messages: [...messages, { type: 'user', content: inputValue }],
      inputValue: ''
    })
    
    try {
      // 调用后端API
      const res = await wx.request({
        url: 'https://你的域名/run',
        method: 'POST',
        data: { user_input: inputValue }
      })
      
      // 添加AI回复
      this.setData({
        messages: [...this.data.messages, { 
          type: 'ai', 
          content: res.data.function_response || res.data.spot_story 
        }]
      })
    } catch (error) {
      wx.showToast({ title: '网络错误', icon: 'none' })
    }
  }
})
```

### 11.4 配置服务器域名

1. 登录小程序后台
2. 开发 → 开发管理 → 开发设置 → 服务器域名
3. 点击"修改"
4. 添加域名：
   - request合法域名：`https://你的域名`

---

## 第十二步：提交审核发布

### 12.1 上传代码

1. 在微信开发者工具中，点击右上角"上传"
2. 填写版本号：1.0.0
3. 填写项目备注：初始版本
4. 点击"上传"

### 12.2 提交审核

1. 登录小程序后台
2. 管理 → 版本管理
3. 找到"开发版本"，点击"提交审核"
4. 填写审核信息：
   - 功能页面：首页、对话页
   - 功能介绍：桐庐旅游AI助手
5. 提交等待审核（1-7天）

### 12.3 发布上线

审核通过后：
1. 点击"发布"
2. 选择发布方式：全量发布
3. 确认发布

---

## 常见问题解答

### Q1: pip install 报错怎么办？

**A:** 尝试以下方法：
```bash
# 方法1：使用国内镜像
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 方法2：更新pip
python -m pip install --upgrade pip
```

### Q2: 服务启动报错"端口被占用"？

**A:** 检查端口占用：
```bash
# Windows
netstat -ano | findstr :5000

# Mac/Linux
lsof -i :5000

# 杀掉占用进程
kill -9 进程ID
```

### Q3: 小程序请求报"域名不合法"？

**A:** 
1. 确保域名已备案
2. 确保使用HTTPS
3. 确保在小程序后台配置了服务器域名

### Q4: 如何查看服务器日志？

**A:** 
```bash
# 查看应用日志
tail -f /var/log/tonglu-travel/app.log

# 查看Nginx日志
tail -f /var/log/nginx/error.log
```

### Q5: 如何更新代码？

**A:**
```bash
# 在服务器上
cd /var/www/tonglu-travel-assistant
git pull

# 重启服务
systemctl restart tonglu-travel
```

### Q6: 没有域名怎么办？

**A:** 
- 可以先使用服务器IP测试
- 购买域名：阿里云/腾讯云，约10-50元/年
- 域名需要备案（约10-20天）

---

## 📞 需要帮助？

如果遇到问题：

1. **查看日志**
   ```bash
   journalctl -u tonglu-travel -f
   ```

2. **检查服务状态**
   ```bash
   systemctl status tonglu-travel
   ```

3. **重启服务**
   ```bash
   systemctl restart tonglu-travel
   ```

---

## 🎉 恭喜完成部署！

现在你的桐庐旅游百事通小程序已经上线了！

### 下一步建议：

1. ✅ 测试所有功能
2. ✅ 收集用户反馈
3. ✅ 持续优化功能
4. ✅ 开始运营推广

祝你小程序运营成功！🚀
