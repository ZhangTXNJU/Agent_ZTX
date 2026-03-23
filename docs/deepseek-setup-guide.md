# DeepSeek 配置指南

## 🎯 为什么选择 DeepSeek?

1. **100% 兼容 OpenAI API** - 无需修改代码,只需改配置
2. **价格极低** - 比 OpenAI 便宜 50-100 倍
3. **性能优秀** - DeepSeek-V3 接近 GPT-4 水平
4. **国内访问** - 无需科学上网
5. **注册简单** - 手机号验证,送免费额度

---

## 📝 Step 1: 注册账号(3分钟)

### 1.1 访问官网
```
https://platform.deepseek.com/
```

### 1.2 注册流程
1. 点击右上角 "注册" 或 "登录"
2. 选择 "手机号注册"
3. 输入手机号
4. 输入验证码
5. 设置密码(可选,也可以验证码登录)
6. 完成注册

**新用户福利**: 注册即送 500 万 tokens 免费额度(约 5 元)

---

## 🔑 Step 2: 创建 API Key(1分钟)

### 2.1 进入 API Keys 页面
1. 登录后,点击左侧菜单 "API Keys"
2. 或直接访问: https://platform.deepseek.com/api_keys

### 2.2 创建密钥
1. 点击 "创建 API Key"
2. 输入密钥名称(例如: "Agent 项目")
3. 点击 "创建"
4. **重要**: 立即复制 API Key,格式为 `sk-xxxxxxxxxxxxxxxx`
5. **注意**: API Key 只显示一次,务必保存好

---

## 💰 Step 3: 充值(可选,1分钟)

### 3.1 为什么要充值?
- 免费额度用完后需要充值
- 最低充值 1 元
- 1 元可以跑几千轮对话

### 3.2 充值流程
1. 点击左侧菜单 "账户管理" → "充值"
2. 选择充值金额(最低 1 元)
3. 支持支付宝/微信支付
4. 充值即时到账

### 3.3 价格参考
| 模型 | 价格(每百万 tokens) | 说明 |
|------|-------------------|------|
| deepseek-chat | ¥1 (输入) / ¥2 (输出) | 标准对话模型 |
| deepseek-coder | ¥1 (输入) / ¥2 (输出) | 代码专用模型 |

**对比**: OpenAI GPT-3.5 约 ¥100/百万 tokens,GPT-4 约 ¥700/百万 tokens

---

## ⚙️ Step 4: 配置项目(1分钟)

### 4.1 复制配置文件
```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env
```

### 4.2 编辑 .env 文件
用文本编辑器打开 `.env`,修改以下内容:

```ini
# DeepSeek 配置
OPENAI_API_KEY=sk-你的真实API-Key
OPENAI_BASE_URL=https://api.deepseek.com
OPENAI_MODEL=deepseek-chat

# 其他配置保持默认即可
OPENAI_TEMPERATURE=0.7
OPENAI_MAX_TOKENS=2000
```

**关键参数说明**:
- `OPENAI_API_KEY`: 你在 Step 2 创建的 API Key
- `OPENAI_BASE_URL`: DeepSeek 的 API 地址(固定值)
- `OPENAI_MODEL`: 模型名称
  - `deepseek-chat`: 通用对话模型(推荐)
  - `deepseek-coder`: 代码专用模型

---

## 🚀 Step 5: 运行测试

### 5.1 安装依赖(如果还没安装)
```bash
pip install -r requirements.txt
```

### 5.2 运行程序
```bash
python main.py
```

### 5.3 预期输出
```
🤖 AI Agent 启动中...
✅ 配置加载成功: model=deepseek-chat
2026-03-23 15:30:00 | INFO     | ... | 日志系统初始化成功
2026-03-23 15:30:00 | INFO     | ... | LLM 客户端初始化成功: model=deepseek-chat

╭──────────── AI Agent ────────────╮
│  🤖 AI Agent 欢迎你!              │
│  输入你的问题开始对话             │
╰───────────────────────────────────╯

💬 You: _
```

### 5.4 测试对话
```
💬 You: 你好

Agent: 你好!我是 AI 助手,很高兴为你服务。有什么我可以帮助你的吗?
```

---

## 📚 API 参数详解

### Temperature (温度)
控制输出的随机性和创造性

| 值 | 效果 | 适用场景 |
|----|------|---------|
| 0.0 - 0.3 | 最确定,回复稳定 | 知识问答、代码生成 |
| 0.4 - 0.7 | 平衡创造性和准确性 | 日常对话(默认) |
| 0.8 - 1.0 | 较随机,更有创造性 | 创意写作 |
| 1.0 - 2.0 | 非常随机 | 脑暴、创意发散 |

### Max Tokens
单次回复的最大长度

| 值 | 约等于字数 | 说明 |
|----|-----------|------|
| 500 | ~750 中文字 | 简短回复 |
| 1000 | ~1500 中文字 | 中等回复 |
| 2000 | ~3000 中文字 | 详细回复(默认) |
| 4000 | ~6000 中文字 | 长文本 |

**注意**: Token 数量影响成本,设置合理的上限可以节省费用

---

## ❓ 常见问题

### Q1: API Key 提示无效?
**A**: 检查以下几点:
1. API Key 是否完整复制(包含 `sk-` 前缀)
2. API Key 是否有多余的空格
3. 账户是否有余额(新用户有免费额度)
4. API Key 是否已过期或被删除

### Q2: 连接超时?
**A**: 可能原因:
1. 网络问题 - 检查网络连接
2. API 服务维护 - 稍后重试
3. 防火墙拦截 - 检查防火墙设置

### Q3: 速率限制错误?
**A**: DeepSeek 有速率限制:
- 免费用户: 60 次/分钟
- 充值用户: 更高限制
- 解决方法: 等待 1 分钟后重试,或充值升级

### Q4: 回复质量不如预期?
**A**: 调整参数:
1. 提高 `temperature` (0.7 → 1.0) 增加创造性
2. 调整 System Prompt,更明确地定义角色
3. 尝试不同的模型(如 `deepseek-coder` 用于代码)

### Q5: 成本如何计算?
**A**: 
- 输入: ¥1 / 百万 tokens
- 输出: ¥2 / 百万 tokens
- 示例: 一次 1000 字的对话约 0.003 元
- 1 元可以进行约 300+ 次完整对话

---

## 🔄 切换到其他服务

### 硅基流动(更多模型选择)
```ini
OPENAI_API_KEY=sk-your-siliconflow-key
OPENAI_BASE_URL=https://api.siliconflow.cn/v1
OPENAI_MODEL=deepseek-ai/DeepSeek-V3
```

### 智谱 AI (GLM-4)
```ini
OPENAI_API_KEY=sk-your-zhipu-key
OPENAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
OPENAI_MODEL=glm-4
```

### 回到 OpenAI
```ini
OPENAI_API_KEY=sk-your-openai-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-3.5-turbo
```

---

## 📊 性能对比

| 指标 | DeepSeek-V3 | GPT-3.5 | GPT-4 |
|------|------------|---------|-------|
| 价格 | ¥1/百万 | ¥100/百万 | ¥700/百万 |
| 速度 | 快 | 快 | 中等 |
| 中文能力 | 优秀 | 良好 | 优秀 |
| 代码能力 | 优秀 | 良好 | 优秀 |
| 推理能力 | 优秀 | 良好 | 优秀 |

**结论**: 对于本项目,DeepSeek 性价比最高,完全够用!

---

## 🔗 相关链接

- DeepSeek 官网: https://platform.deepseek.com/
- API 文档: https://platform.deepseek.com/api-docs/
- 使用指南: https://platform.deepseek.com/docs
- 价格说明: https://platform.deepseek.com/pricing
- 社区交流: https://github.com/deepseek-ai

---

## ✅ 配置检查清单

完成以下步骤后,你就可以开始使用了:

- [ ] 已注册 DeepSeek 账号
- [ ] 已创建并保存 API Key
- [ ] 已充值(至少 1 元)或使用免费额度
- [ ] 已复制 `.env.example` 为 `.env`
- [ ] 已在 `.env` 中填写真实的 API Key
- [ ] 已运行 `python main.py` 测试成功
- [ ] 成功进行了第一次对话

**全部完成后,你就可以开始愉快地开发 AI Agent 了!** 🎉
