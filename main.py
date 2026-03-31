#!/usr/bin/env python3
"""
AI 语音终端 - 主程序
整合音频输入、STT、Agent、TTS、OLED 显示

硬件:
- Raspberry Pi
- USB 麦克风
- 蓝牙音箱
- 1.3 寸 SH1106 OLED (I2C)

使用:
    python main.py
"""

import sys
import time
import signal
import argparse
from typing import Optional
from dataclasses import dataclass
from enum import Enum

# 导入各模块
from audio_input import AudioInput, AudioConfig
from stt import SpeechToText, STTConfig, STTEngine
from agent import Agent, AgentConfig, AgentBackend
from tts import TextToSpeech, TTSConfig, TTSEngine
from oled import OLEDDisplay, DisplayConfig, DisplayState


class VoiceAssistantState(Enum):
    """助手状态"""
    IDLE = "idle"
    INITIALIZING = "initializing"
    READY = "ready"
    LISTENING = "listening"
    PROCESSING = "processing"
    SPEAKING = "speaking"
    ERROR = "error"


@dataclass
class AssistantConfig:
    """助手配置"""
    # 音频
    audio_device: int = None      # 自动检测
    sample_rate: int = 16000
    
    # STT
    stt_engine: str = "google"    # google, vosk, sphinx
    stt_language: str = "zh-CN"
    
    # Agent
    agent_backend: str = "mock"   # mock, openai, local
    agent_api_key: str = ""
    
    # TTS
    tts_engine: str = "pyttsx3"   # pyttsx3, gtts
    tts_language: str = "zh"
    tts_rate: int = 150
    
    # OLED
    oled_enabled: bool = True
    i2c_bus: int = 1
    i2c_address: int = 0x3C
    
    # 行为
    auto_listen: bool = True      # 自动连续监听
    wake_word: str = ""           # 唤醒词 (留空禁用)
    verbose: bool = False         # 详细输出


class VoiceAssistant:
    """语音助手主类"""
    
    def __init__(self, config: Optional[AssistantConfig] = None):
        self.config = config or AssistantConfig()
        self.state = VoiceAssistantState.IDLE
        
        # 组件
        self.audio: Optional[AudioInput] = None
        self.stt: Optional[SpeechToText] = None
        self.agent: Optional[Agent] = None
        self.tts: Optional[TextToSpeech] = None
        self.oled: Optional[OLEDDisplay] = None
        
        # 运行控制
        self._running = False
        
        # 设置信号处理
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
    
    def _signal_handler(self, signum, frame):
        """信号处理"""
        print("\n收到终止信号，正在退出...")
        self.stop()
    
    def init(self) -> bool:
        """初始化所有组件"""
        self.state = VoiceAssistantState.INITIALIZING
        print("=" * 50)
        print("AI 语音终端 初始化")
        print("=" * 50)
        
        # 初始化 OLED
        if self.config.oled_enabled:
            print("[1/5] 初始化 OLED 显示...")
            self.oled = OLEDDisplay(DisplayConfig(
                i2c_bus=self.config.i2c_bus,
                i2c_address=self.config.i2c_address
            ))
            if self.oled.init():
                self.oled.set_state(DisplayState.READY)
                print("      ✓ OLED 就绪")
            else:
                print("      ✗ OLED 失败，继续运行")
                self.config.oled_enabled = False
        else:
            print("[1/5] OLED 已禁用")
        
        # 初始化音频
        print("[2/5] 初始化音频输入...")
        self.audio = AudioInput(AudioConfig(sample_rate=self.config.sample_rate))
        devices = self.audio.list_devices()
        if devices:
            print(f"      ✓ 找到 {len(devices)} 个音频设备")
            for dev in devices:
                print(f"        - [{dev['index']}] {dev['name']}")
        else:
            print("      ✗ 未找到音频设备")
        
        # 初始化 STT
        print(f"[3/5] 初始化 STT ({self.config.stt_engine})...")
        stt_engine_map = {
            "google": STTEngine.GOOGLE,
            "vosk": STTEngine.VOSK,
            "sphinx": STTEngine.SPHINX
        }
        self.stt = SpeechToText(STTConfig(
            engine=stt_engine_map.get(self.config.stt_engine, STTEngine.GOOGLE),
            language=self.config.stt_language
        ))
        print("      ✓ STT 就绪")
        
        # 初始化 Agent
        print(f"[4/5] 初始化 Agent ({self.config.agent_backend})...")
        agent_backend_map = {
            "mock": AgentBackend.MOCK,
            "openai": AgentBackend.OPENAI,
            "local": AgentBackend.LOCAL
        }
        self.agent = Agent(AgentConfig(
            backend=agent_backend_map.get(self.config.agent_backend, AgentBackend.MOCK),
            api_key=self.config.agent_api_key
        ))
        print("      ✓ Agent 就绪")
        
        # 初始化 TTS
        print(f"[5/5] 初始化 TTS ({self.config.tts_engine})...")
        tts_engine_map = {
            "pyttsx3": TTSEngine.PYTTSX3,
            "gtts": TTSEngine.GTTS,
            "edge": TTSEngine.EDGE
        }
        self.tts = TextToSpeech(TTSConfig(
            engine=tts_engine_map.get(self.config.tts_engine, TTSEngine.PYTTSX3),
            language=self.config.tts_language,
            rate=self.config.tts_rate
        ))
        
        # 设置 TTS 回调
        self.tts.on_speak_start = lambda: self._on_speak_start()
        self.tts.on_speak_end = lambda: self._on_speak_end()
        print("      ✓ TTS 就绪")
        
        self.state = VoiceAssistantState.READY
        print("=" * 50)
        print("✓ 初始化完成，助手就绪!")
        print("=" * 50)
        
        return True
    
    def run(self):
        """运行助手主循环"""
        if not self._running:
            self._running = True
        
        self._set_display(DisplayState.READY)
        print("\n按 Ctrl+C 退出\n")
        
        # 欢迎语
        self._speak("你好，我是语音助手")
        
        while self._running:
            try:
                self._listen_and_respond()
                
                if not self.config.auto_listen:
                    print("\n按 Enter 继续，或输入 q 退出：", end="")
                    cmd = input()
                    if cmd.lower() == 'q':
                        break
                        
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"\n错误：{e}")
                if self.config.verbose:
                    import traceback
                    traceback.print_exc()
                time.sleep(1)
        
        self.stop()
    
    def stop(self):
        """停止助手"""
        self._running = False
        self.state = VoiceAssistantState.IDLE
        
        print("\n正在关闭...")
        
        # 清理资源
        if self.audio:
            self.audio.cleanup()
        if self.oled:
            self.oled.cleanup()
        
        self._set_display(None)
        print("已退出")
    
    def _listen_and_respond(self):
        """监听 - 处理 - 响应循环"""
        # 1. 监听
        text = self._listen()
        if not text:
            return
        
        if self.config.verbose:
            print(f"[识别] {text}")
        
        # 2. 处理
        self._set_display(DisplayState.THINKING)
        response = self.agent.chat(text)
        
        if not response.success:
            self._speak(f"处理失败：{response.error}")
            self._set_display(DisplayState.ERROR)
            return
        
        if self.config.verbose:
            print(f"[响应] {response.text}")
        
        # 3. 响应
        self._set_display(DisplayState.SPEAKING)
        self._speak(response.text)
        
        # 4. 完成
        self._set_display(DisplayState.DONE)
        time.sleep(0.5)
        self._set_display(DisplayState.READY)
    
    def _listen(self) -> Optional[str]:
        """监听语音并返回文本"""
        self._set_display(DisplayState.LISTENING)
        
        try:
            # 使用麦克风直接监听
            text, error = self.stt.listen_microphone()
            
            if error:
                print(f"[STT 错误] {error}")
                self._set_display(DisplayState.ERROR)
                return None
            
            return text
            
        except Exception as e:
            print(f"[监听错误] {e}")
            self._set_display(DisplayState.ERROR)
            return None
    
    def _speak(self, text: str):
        """朗读文本"""
        if not text:
            return
        self.tts.speak(text, block=True)
    
    def _on_speak_start(self):
        """TTS 开始回调"""
        self.state = VoiceAssistantState.SPEAKING
    
    def _on_speak_end(self):
        """TTS 结束回调"""
        self.state = VoiceAssistantState.READY
    
    def _set_display(self, state: Optional[DisplayState], text: str = ""):
        """设置 OLED 显示"""
        if self.oled and self.config.oled_enabled:
            self.oled.set_state(state, text)
        elif state:
            print(f"[显示] {state.value}")


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description="AI 语音终端")
    
    parser.add_argument("--stt", default="google", 
                        choices=["google", "vosk", "sphinx"],
                        help="STT 引擎")
    parser.add_argument("--agent", default="mock",
                        choices=["mock", "openai", "local"],
                        help="Agent 后端")
    parser.add_argument("--tts", default="pyttsx3",
                        choices=["pyttsx3", "gtts"],
                        help="TTS 引擎")
    parser.add_argument("--no-oled", action="store_true",
                        help="禁用 OLED 显示")
    parser.add_argument("--no-auto", action="store_true",
                        help="禁用自动连续监听")
    parser.add_argument("--api-key", default="",
                        help="API Key (OpenAI 等)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="详细输出")
    
    return parser.parse_args()


def main():
    """主函数"""
    args = parse_args()
    
    config = AssistantConfig(
        stt_engine=args.stt,
        agent_backend=args.agent,
        tts_engine=args.tts,
        agent_api_key=args.api_key,
        oled_enabled=not args.no_oled,
        auto_listen=not args.no_auto,
        verbose=args.verbose
    )
    
    assistant = VoiceAssistant(config)
    
    if assistant.init():
        assistant.run()
    else:
        print("初始化失败")
        sys.exit(1)


if __name__ == "__main__":
    main()
