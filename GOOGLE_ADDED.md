# 🎉 Google 支持已添加！

## ✅ 完成的工作

### 1. **Agent 模块更新** (`agent.py`)
- ✅ 添加 `GOOGLE` 后端
- ✅ 添加 `google_api_key` 配置参数
- ✅ 实现 `_chat_google()` 方法
- ✅ 支持 Google Gemini API

### 2. **新增文件**
- ✅ `main_google.py` - Google 版主程序
- ✅ `main_mock.py` - Mock 测试版本
- ✅ `GOOGLE_GUIDE.md` - Google 使用指南
- ✅ `COMPARISON.md` - 版本对比文档
- ✅ 更新 `.env.example` - 添加 Google 配置

## 📦 现在支持 3 个版本

| 版本 | 文件 | STT | AI | 适用场景 |
|------|------|-----|----|----------|
| **Google** | `main_google.py` | Google (免费) | Gemini | 国外/免费 |
| **阿里云** | `main_aliyun.py` | 阿里云 | 通义千问 | 国内/稳定 |
| **Mock** | `main_mock.py` | Google (免费) | Mock | 测试/开发 |

## 🚀 快速开始

### 1. 获取 Google API Key
访问：https://makersuite.google.com/app/apikey

### 2. 配置
```bash
cd /home/quanxg/.picoclaw/workspace/voice_assistant
cp .env.example .env
nano .env
```

添加：
```bash
GOOGLE_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GOOGLE_MODEL=gemini-2.0-flash-exp
```

### 3. 运行
```bash
# Google 版本
venv/bin/python main_google.py

# Mock 测试版本 (无需 API Key)
venv/bin/python main_mock.py

# 阿里云版本
venv/bin/python main_aliyun.py
```

## 🆚 Google vs 阿里云

| 功能 | Google | 阿里云 |
|------|--------|--------|
| **STT (语音识别)** | ✅ 免费 | ❌ 需付费 |
| **AI 对话** | 💰 按量付费 | 💰 按量付费 |
| **网络要求** | 需科学上网 | 国内直连 |
| **中文识别** | 95% | 98% |
| **配置难度** | 简单 | 中等 |

## 💰 定价参考

### Google Gemini
- **Gemini 2.0 Flash**：免费 (实验期)
- **Gemini 1.5 Flash**：$0.075/百万 tokens
- **Gemini 1.5 Pro**：$3.50/百万 tokens

### 阿里云通义千问
- **qwen-turbo**：¥0.008/千 tokens
- **qwen-plus**：¥0.04/千 tokens
- **qwen-max**：¥0.12/千 tokens

## 📚 文档

- 📖 [Google 使用指南](GOOGLE_GUIDE.md)
- 📖 [阿里云使用指南](ALIYUN_GUIDE.md)
- 📖 [版本对比](COMPARISON.md)
- 📖 [主 README](README.md)

## 🎯 推荐配置

### 国外用户
```bash
# 使用 Google 全家桶
venv/bin/python main_google.py
```

### 国内用户
```bash
# 使用阿里云全家桶
venv/bin/python main_aliyun.py
```

### 混合配置
```python
# Google STT (免费) + 阿里云 AI (稳定)
stt_config = STTConfig(engine=STTEngine.GOOGLE)
agent_config = AgentConfig(backend=AgentBackend.ALIYUN)
```

## 🔧 故障排除

### 问题：未设置 GOOGLE_API_KEY
```
⚠️  警告：未设置 GOOGLE_API_KEY
```
**解决**：
```bash
export GOOGLE_API_KEY=your_key
```

### 问题：网络连接失败
```
❌ 识别错误：网络请求失败
```
**解决**：
- 检查网络连接
- 确保能访问 `google.com`
- 考虑使用阿里云版本

## 📊 项目结构

```
voice_assistant/
├── agent.py              # AI 对话模块 (支持 OpenAI, Google, 阿里云)
├── stt.py                # 语音识别模块 (支持 Google, Vosk, 阿里云)
├── tts.py                # 语音合成模块
├── oled_display.py       # OLED 显示模块
├── main_google.py        # Google 版本 ⭐ 新增
├── main_aliyun.py        # 阿里云版本
├── main_mock.py          # Mock 测试版本 ⭐ 新增
├── GOOGLE_GUIDE.md       # Google 指南 ⭐ 新增
├── ALIYUN_GUIDE.md       # 阿里云指南
├── COMPARISON.md         # 版本对比 ⭐ 新增
├── .env.example          # 配置模板
└── README.md             # 主文档
```

## ✨ 下一步

1. **测试运行**：`venv/bin/python main_mock.py` (无需 API Key)
2. **获取 API Key**：https://makersuite.google.com/app/apikey
3. **配置环境**：编辑 `.env` 文件
4. **开始使用**：`venv/bin/python main_google.py`

## 🎓 学习资源

- [Google AI Studio](https://makersuite.google.com/)
- [Gemini API 文档](https://ai.google.dev/gemini-api/docs)
- [阿里云 DashScope](https://dashscope.console.aliyun.com/)

---

**有问题？** 查看对应的 GUIDE.md 文件！
