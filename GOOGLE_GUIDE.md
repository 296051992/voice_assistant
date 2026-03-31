# Google 版本使用指南

## 📋 概述

本版本使用 **Google 服务**：
- **语音识别 (STT)**：Google Web Speech API (免费)
- **AI 对话**：Google Gemini (需要 API Key)
- **语音合成 (TTS)**：本地 eSpeak (免费)

## 🆚 Google vs 阿里云

| 功能 | Google | 阿里云 |
|------|--------|--------|
| **STT (语音识别)** | ✅ 免费 | ❌ 需付费 |
| **AI 对话** | 💰 按量付费 | 💰 按量付费 |
| **TTS (语音合成)** | ✅ 本地免费 | ✅ 本地免费 |
| **配置难度** | 简单 | 中等 |

## 🚀 快速开始

### 1. 获取 Google API Key

1. 访问 [Google AI Studio](https://makersuite.google.com/app/apikey)
2. 登录 Google 账号
3. 点击 "Create API Key"
4. 复制 API Key (格式：`AIza...`)

### 2. 配置环境变量

```bash
cd /home/quanxg/.picoclaw/workspace/voice_assistant
nano .env
```

添加以下内容：

```bash
# Google Gemini API Key (必需)
GOOGLE_API_KEY=AIzaSyxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# 可选：选择模型
GOOGLE_MODEL=gemini-2.0-flash-exp
```

### 3. 安装依赖

```bash
# 系统依赖
sudo apt install -y python3-pyaudio portaudio19-dev espeak-ng

# Python 包
venv/bin/pip install SpeechRecognition --timeout 300
```

### 4. 运行

```bash
venv/bin/python main_google.py
```

## 🎯 Google Gemini 模型选择

| 模型 | 特点 | 适用场景 |
|------|------|----------|
| `gemini-2.0-flash-exp` | 最快，实验性 | 实时对话 |
| `gemini-1.5-flash` | 快速，稳定 | 日常对话 |
| `gemini-1.5-pro` | 强大，准确 | 复杂任务 |
| `gemini-1.5-flash-8b` | 轻量，便宜 | 简单任务 |

在 `.env` 中设置：

```bash
GOOGLE_MODEL=gemini-1.5-flash
```

## 💰 定价参考

Google Gemini 定价 (2025)：

| 模型 | 输入 | 输出 |
|------|------|------|
| Gemini 2.0 Flash | 免费 (实验期) | 免费 (实验期) |
| Gemini 1.5 Flash | $0.075/百万 tokens | $0.30/百万 tokens |
| Gemini 1.5 Pro | $3.50/百万 tokens | $10.50/百万 tokens |

**示例**：1000 次对话 (每次 100 tokens)
- Flash：约 $0.01
- Pro：约 $0.35

## ⚙️ 配置选项

### STT 配置

```python
stt_config = STTConfig(
    engine=STTEngine.GOOGLE,  # 使用 Google
    language="zh-CN",          # 中文
    timeout=5,                 # 监听超时
    phrase_timeout=3           # 短语超时
)
```

### Agent 配置

```python
agent_config = AgentConfig(
    backend=AgentBackend.GOOGLE,
    google_api_key="your_key",
    model="gemini-2.0-flash-exp",
    max_tokens=500,
    temperature=0.7,
    system_prompt="你是一个语音助手..."
)
```

## 🔧 故障排除

### 问题 1：未设置 API Key

```
⚠️  警告：未设置 GOOGLE_API_KEY
```

**解决**：
```bash
export GOOGLE_API_KEY=your_key
# 或在
```

### 问题 2：网络连接失败

```
❌ 识别错误：网络请求失败
```

**解决**：
- 检查网络连接
- 确保能访问 `google.com`

### 问题 3：麦克风权限

```
❌ 麦克风错误：...
```

**解决**：
```bash
# 检查麦克风
arecord -l

# 测试录音
arecord -f cd -d 5 test.wav
aplay test.wav
```

## 📊 性能对比

| 指标 | Google | 阿里云 |
|------|--------|--------|
| STT 响应时间 | ~2-3s | ~1-2s |
| AI 响应时间 | ~1-2s | ~1-2s |
| 准确率 (中文) | 95% | 98% |
| 稳定性 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

## 🎓 最佳实践

1. **开发测试**：使用 `gemini-2.0-flash-exp` (免费)
2. **生产环境**：使用 `gemini-1.5-flash` (性价比高)
3. **复杂任务**：使用 `gemini-1.5-pro` (最强)
4. **离线需求**：考虑使用 Vosk (STT) + 本地模型

## 📚 更多资源

- [Google AI Studio](https://makersuite.google.com/)
- [Gemini API 文档](https://ai.google.dev/gemini-api/docs)
- [定价详情](https://ai.google.dev/pricing)

## ❓ 常见问题

**Q: Google STT 完全免费吗？**
A: 是的，Google Web Speech API 完全免费，但有频率限制。

**Q: Gemini 有免费额度吗？**
A: Gemini 2.0 Flash 目前免费，其他模型有免费试用额度。

**Q: 可以同时使用 Google STT 和阿里云 AI 吗？**
A: 可以！修改配置即可：
```python
stt_config = STTConfig(engine=STTEngine.GOOGLE)
agent_config = AgentConfig(backend=AgentBackend.ALIYUN)
```

**Q: 如何切换回阿里云版本？**
A: 运行 `main_aliyun.py` 而不是 `main_google.py`
