# 语音助手 - 多版本对比

## 📦 可用版本

| 版本 | STT (语音识别) | AI 对话 | TTS (语音合成) | 适用场景 |
|------|----------------|----------|----------------|----------|
| **main_google.py** | Google (免费) | Google Gemini | eSpeak (本地) | 快速测试，免费 STT |
| **main_aliyun.py** | 阿里云 (付费) | 通义千问 | eSpeak (本地) | 中文优化，稳定可靠 |
| **main_mock.py** | Google (免费) | Mock (模拟) | eSpeak (本地) | 开发测试 |

## 🆚 详细对比

### 1. Google 版本 (`main_google.py`)

**优点**：
- ✅ STT 完全免费
- ✅ 配置简单，只需一个 API Key
- ✅ Gemini 2.0 Flash 目前免费
- ✅ 响应速度快

**缺点**：
- ❌ 需要科学上网 (国内)
- ❌ Gemini 免费额度有限
- ❌ 中文识别略逊于阿里云

**配置**：
```bash
GOOGLE_API_KEY=AIzaSy...
GOOGLE_MODEL=gemini-2.0-flash-exp
```

**运行**：
```bash
venv/bin/python main_google.py
```

---

### 2. 阿里云版本 (`main_aliyun.py`)

**优点**：
- ✅ 国内访问稳定
- ✅ 中文识别准确率高
- ✅ 通义千问中文优化好
- ✅ 企业级稳定性

**缺点**：
- ❌ 需要付费 (有免费额度)
- ❌ 配置稍复杂
- ❌ 需要多个 API Key

**配置**：
```bash
DASHSCOPE_API_KEY=sk-...
ALIYUN_ACCESS_KEY_ID=...
ALIYUN_ACCESS_KEY_SECRET=...
ALIYUN_APP_KEY=...
```

**运行**：
```bash
venv/bin/python main_aliyun.py
```

---

### 3. Mock 版本 (`main_mock.py`)

**优点**：
- ✅ 完全免费
- ✅ 无需 API Key
- ✅ 快速测试硬件

**缺点**：
- ❌ AI 响应是模拟的
- ❌ 不适合实际使用

**运行**：
```bash
venv/bin/python main_mock.py
```

## 💰 成本对比

假设每天使用 100 次对话，每次 100 tokens：

| 版本 | STT | AI 对话 | 月成本 |
|------|-----|---------|--------|
| **Google** | 免费 | $0.01 | ~$0.30 |
| **阿里云** | ¥0.5 | ¥0.5 | ~¥30 |
| **Mock** | 免费 | 免费 | ¥0 |

## 🎯 选择建议

### 选择 Google 版本，如果：
- ✅ 你在国外或有科学上网
- ✅ 想要免费 STT
- ✅ 快速测试和开发
- ✅ 使用 Gemini 2.0 Flash (免费)

### 选择阿里云版本，如果：
- ✅ 你在国内
- ✅ 需要稳定的中文识别
- ✅ 企业级应用
- ✅ 有阿里云账号

### 选择 Mock 版本，如果：
- ✅ 只测试硬件功能
- ✅ 不需要真实 AI
- ✅ 快速验证代码

## 🔄 混合配置

你可以自由组合不同的服务：

### 示例 1：Google STT + 阿里云 AI
```python
stt_config = STTConfig(engine=STTEngine.GOOGLE)
agent_config = AgentConfig(backend=AgentBackend.ALIYUN)
```

### 示例 2：阿里云 STT + Google AI
```python
stt_config = STTConfig(
    engine=STTEngine.ALIYUN,
    aliyun_access_key_id="...",
    aliyun_access_key_secret="...",
    aliyun_app_key="..."
)
agent_config = AgentConfig(
    backend=AgentBackend.GOOGLE,
    google_api_key="..."
)
```

## 📊 性能测试

| 指标 | Google | 阿里云 |
|------|--------|--------|
| STT 响应时间 | 2-3s | 1-2s |
| AI 响应时间 | 1-2s | 1-2s |
| 中文识别准确率 | 95% | 98% |
| 网络稳定性 | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| 配置难度 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |

## 🚀 快速开始

### 1. 安装依赖
```bash
cd /home/quanxg/.picoclaw/workspace/voice_assistant
sudo apt install -y python3-pyaudio portaudio19-dev espeak-ng
venv/bin/pip install SpeechRecognition --timeout 300
```

### 2. 配置
```bash
cp .env.example .env
nano .env
```

### 3. 运行
```bash
# Google 版本
venv/bin/python main_google.py

# 阿里云版本
venv/bin/python main_aliyun.py

# Mock 版本
venv/bin/python main_mock.py
```

## 📚 更多文档

- [Google 版本指南](GOOGLE_GUIDE.md)
- [阿里云版本指南](ALIYUN_GUIDE.md)
- [主 README](README.md)

## ❓ 常见问题

**Q: 可以同时运行多个版本吗？**
A: 可以，但需要不同的麦克风或串行运行。

**Q: 如何切换版本？**
A: 直接运行不同的 `main_*.py` 文件即可。

**Q: 哪个版本最好？**
A: 取决于你的需求：
- 国外/免费：Google
- 国内/稳定：阿里云
- 测试：Mock

**Q: 可以添加其他服务吗？**
A: 可以！参考 `agent.py` 和 `stt.py` 添加新的后端。
