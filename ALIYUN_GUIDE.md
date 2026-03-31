# 阿里云语音终端使用指南

## 📋 前置准备

### 1. 获取阿里云 API Key

#### 通义千问 (DashScope API)
1. 访问：https://dashscope.console.aliyun.com/
2. 登录阿里云账号
3. 创建 API Key
4. 复制 API Key

#### 阿里云语音识别 (可选)
1. 访问：https://nls-portal.console.aliyun.com/
2. 开通"智能语音交互"服务
3. 创建项目，获取 AppKey
4. 创建 AccessKey ID 和 AccessKey Secret

### 2. 安装依赖

```bash
cd /home/quanxg/.picoclaw/workspace/voice_assistant

# 系统依赖
sudo apt install -y python3-pyaudio portaudio19-dev espeak-ng

# Python 基础包
venv/bin/pip install numpy sounddevice pyttsx3 pillow requests python-dotenv

# 语音识别
venv/bin/pip install SpeechRecognition

# 阿里云 SDK (可选，用于阿里云语音识别)
venv/bin/pip install alibabacloud-nls

# OLED 显示
venv/bin/pip install luma.oled smbus2 cbor2
```

### 3. 配置环境变量

```bash
# 复制示例配置
cp .env.example .env

# 编辑配置
nano .env
```

填写以下内容：

```bash
# 通义千问 API Key (必需)
DASHSCOPE_API_KEY=sk-xxxxxxxxxxxxxxxx

# 阿里云语音识别 (可选，不填则使用 Google 免费识别)
ALIYUN_ACCESS_KEY_ID=your_access_key_id
ALIYUN_ACCESS_KEY_SECRET=your_access_key_secret
ALIYUN_APP_KEY=your_app_key

# OpenAI (可选)
OPENAI_API_KEY=your_openai_api_key
```

## 🚀 运行

### 方式 1：使用阿里云完整版 (推荐)

```bash
venv/bin/python main_aliyun.py
```

**功能：**
- ✅ 阿里云语音识别 (或 Google 免费识别)
- ✅ 阿里云通义千问
- ✅ 本地 TTS
- ✅ OLED 显示

### 方式 2：使用主程序 (需修改配置)

编辑 `main.py`，修改以下部分：

```python
# STT 配置
stt_config = STTConfig(
    engine=STTEngine.ALIYUN,  # 改为 ALIYUN
    aliyun_access_key_id=os.getenv("ALIYUN_ACCESS_KEY_ID"),
    aliyun_access_key_secret=os.getenv("ALIYUN_ACCESS_KEY_SECRET"),
    aliyun_app_key=os.getenv("ALIYUN_APP_KEY")
)

# Agent 配置
agent_config = AgentConfig(
    backend=AgentBackend.ALIYUN,  # 改为 ALIYUN
    model="qwen-turbo",  # 通义千问模型
    aliyun_dashscope_api_key=os.getenv("DASHSCOPE_API_KEY")
)
```

然后运行：

```bash
venv/bin/python main.py
```

## 🎯 模型选择

通义千问支持以下模型：

| 模型 | 说明 | 价格 |
|------|------|------|
| qwen-turbo | 快速响应 | ¥0.008/千tokens |
| qwen-plus | 平衡性能 | ¥0.04/千tokens |
| qwen-max | 最强性能 | ¥0.12/千tokens |

修改 `model` 参数即可切换：

```python
model="qwen-plus"  # 使用 qwen-plus
```

## 📊 测试

```bash
# 测试所有模块
venv/bin/python test.py --module all

# 测试单个模块
venv/bin/python test.py --module agent
venv/bin/python test.py --module stt
```

## 🔧 故障排除

### 问题 1：通义千问连接失败
```
❌ 错误：阿里云请求失败：连接超时
```
**解决：**
- 检查网络连接
- 确认 API Key 正确
- 检查是否在阿里云服务区域限制内

### 问题 2：语音识别失败
```
❌ 错误：阿里云配置不完整
```
**解决：**
- 填写 `.env` 中的阿里云配置
- 或改用 Google 免费识别：`engine=STTEngine.GOOGLE`

### 问题 3：OLED 不显示
```
⚠ OLED 初始化失败：I2C device not found
```
**解决：**
- 检查硬件连接
- 启用 I2C：`sudo raspi-config`
- 检查设备地址：`i2cdetect -y 1`

## 💡 提示

1. **免费额度**：通义千问有免费额度，适合测试
2. **语音识别**：Google 免费识别在国内可能不稳定，建议使用阿里云
3. **离线模式**：可使用 Vosk 离线识别，无需网络
4. **本地模型**：可使用 Ollama 运行本地大模型

## 📝 示例对话

```
🎤 正在听...
🔍 识别中...
👤 您：你好
🤖 助手：你好！我是你的语音助手，有什么可以帮你的吗？
✓ 完成

🎤 正在听...
🔍 识别中...
👤 您：今天天气怎么样？
🤖 助手：抱歉，我无法获取实时天气信息。你可以查看天气应用或网站。
✓ 完成
```
