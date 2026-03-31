# AI 语音终端 🎙️

基于 Raspberry Pi 的语音助手控制程序，支持语音输入、AI 推理、语音输出和 OLED 状态显示。

## 硬件要求

- **Raspberry Pi** (3B+/4B/Zero 2W 推荐)
- **USB 麦克风** (或 3.5mm 麦克风)
- **蓝牙音箱** (或 3.5mm 音箱)
- **1.3 寸 SH1106 OLED** (I2C 接口)

## 硬件连接

### OLED 接线 (I2C)

| OLED 引脚 | Raspberry Pi |
|----------|-------------|
| VCC      | 3.3V (Pin 1) |
| GND      | GND (Pin 6)  |
| SCL      | GPIO3 (Pin 5)|
| SDA      | GPIO2 (Pin 3)|

### 启用 I2C

```bash
# 启用 I2C
sudo raspi-config
# 选择：Interface Options → I2C → Yes

# 验证设备
i2cdetect -y 1
# 应该能看到 0x3C 地址
```

## 安装

### 1. 系统依赖

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装音频和 I2C 依赖
sudo apt install -y python3-pyaudio portaudio19-dev \
    python3-pil python3-smbus i2c-tools \
    libatlas-base-dev libopenblas-dev

# 蓝牙音频 (可选)
sudo apt install -y bluez bluez-tools pulseaudio-module-bluetooth
```

### 2. Python 依赖

```bash
cd voice_assistant
pip3 install -r requirements.txt
```

### 3. Vosk 离线模型 (可选)

```bash
# 下载中文模型 (约 40MB)
wget https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip
unzip vosk-model-small-cn-0.22.zip
mv vosk-model-small-cn-0.22 vosk-model-small-cn
```

## 使用

### 快速启动

```bash
# 使用默认配置 (模拟模式，无需 API)
python3 main.py

# 使用 Google STT + pyttsx3 TTS
python3 main.py --stt google --tts pyttsx3

# 使用 OpenAI (需要 API Key)
python3 main.py --agent openai --api-key "sk-xxx"

# 禁用 OLED
python3 main.py --no-oled

# 详细模式
python3 main.py -v
```

### 命令行参数

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--stt` | STT 引擎 (google/vosk/sphinx) | google |
| `--agent` | Agent 后端 (mock/openai/local) | mock |
| `--tts` | TTS 引擎 (pyttsx3/gtts) | pyttsx3 |
| `--no-oled` | 禁用 OLED 显示 | - |
| `--no-auto` | 手动模式 (按 Enter 继续) | - |
| `--api-key` | API Key | - |
| `-v` | 详细输出 | - |

## 模块说明

```
voice_assistant/
├── main.py           # 主程序入口
├── audio_input.py    # 音频输入/录音
├── stt.py            # 语音转文本
├── agent.py          # AI 推理/对话
├── tts.py            # 文本转语音
├── oled.py           # OLED 显示
├── requirements.txt  # Python 依赖
└── README.md         # 说明文档
```

### 状态显示

OLED 屏幕显示以下状态：

| 状态 | 说明 |
|------|------|
| Ready | 就绪，等待语音 |
| Listening | 正在录音 |
| Thinking | AI 处理中 |
| Speaking | 正在播放语音 |
| Done | 完成 |
| Error | 错误 |

## 配置

### 环境变量 (.env)

```bash
# 复制示例配置
cp .env.example .env

# 编辑配置
nano .env
```

### OpenAI 配置

```bash
# 设置 API Key
export OPENAI_API_KEY="sk-xxx"

# 或在 .env 中配置
OPENAI_API_KEY=sk-xxx
```

### 本地模型 (Ollama)

```bash
# 安装 Ollama
curl -fsSL https://ollama.ai/install.sh | sh

# 拉取模型
ollama pull qwen:0.5b

# 运行助手
python3 main.py --agent local
```

## 故障排除

### 音频设备未找到

```bash
# 列出音频设备
arecord -l

# 测试录音
arecord -D plughw:1,0 -f cd test.wav
```

### OLED 不显示

```bash
# 检测 I2C 设备
i2cdetect -y 1

# 检查地址是否正确 (默认 0x3C)
```

### TTS 无声

```bash
# 检查音频输出
aplay -l

# 测试播放
aplay /usr/share/sounds/alsa/Front_Center.wav
```

## 扩展开发

### 添加自定义 Agent

```python
# agent.py
class CustomAgent(Agent):
    def _chat_custom(self, user_input: str):
        # 实现自定义逻辑
        pass
```

### 添加唤醒词

```python
# 在 main.py 中添加
if self.config.wake_word and self.wake_word not in text:
    return
```

## 许可证

MIT License
