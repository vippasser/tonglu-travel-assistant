# 🔐 GitHub Personal Access Token 获取方法

> 如果需要推送代码到GitHub，需要创建Personal Access Token

---

## 快速创建步骤

### 1. 打开链接

直接访问：https://github.com/settings/tokens/new

或者：
1. 登录GitHub
2. 点击右上角头像 → Settings
3. 左侧菜单最下方 → Developer settings
4. Personal access tokens → Tokens (classic)
5. Generate new token (classic)

### 2. 填写配置

| 字段 | 值 |
|------|-----|
| Note | tonglu-travel-upload |
| Expiration | No expiration |
| Select scopes | ✅ 勾选 repo（全部勾选） |

### 3. 生成并复制

点击页面底部的 **"Generate token"** 按钮

**⚠️ 重要**：Token 只显示一次，务必立即复制保存！

Token格式类似：
```
ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 4. 发给助手

把Token发给AI助手，帮你完成代码上传。

---

## 安全提示

- Token 是敏感信息，不要公开发布
- 上传完成后可以删除Token，也可以保留
- 删除Token方法：GitHub → Settings → Developer settings → Personal access tokens → 删除
