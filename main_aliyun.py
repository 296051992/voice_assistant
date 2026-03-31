#!/usr/bin/env python3
"""
AI 语音终端 - 阿里云版本
使用阿里云语音识别 + 通义千问
"""

import os
import sys
import time
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from audio_input import AudioInput, AudioConfig
from stt import SpeechToText, STTConfig, STTEngine
from agent import Agent, AgentConfig, AgentBackend
from tts import TextToSpeech, TTSConfig
from oled import OLED, OLEDConfig


def main():
    print("=" * 50)
    print("AI 语音终端 - 阿里云版本")
    print("=" * 50)
    
    # 检查配置
    dashscope_api_key = os.getenv("DASHSCOPE_API_KEY")
    if not dashscope_api_key:
        print("❌ 错误：未配置 DASHSCOPE_API_KEY")
        print("请在 .env 文件中设置：")
        print("  DASHSCOPE_API_KEY=your_api_key")
        return
    
    # 初始化模块
    print("\n初始化模块...")
    
    # 音频输入
    audio_config = AudioConfig(
        sample_rate=16000,
        channels=1,
        chunk_size=1024
    )
    audio_input = AudioInput(audio_config)
    print("✓ 音频输入")
    
    # STT - 阿里云语音识别
    stt_config = STTConfig(
        engine=STTEngine.ALIYUN,
        language="zh-CN",
        aliyun_access_key_id=os.getenv("ALIYUN_ACCESS_KEY_ID", ""),
        aliyun_access_key_secret=os.getenv("ALIYUN_ACCESS_KEY_SECRET", ""),
        aliyun_app_key=os.getenv("ALIYUN_APP_KEY", "")
    )
    stt = SpeechToText(stt_config)
    print("✓ 阿里云语音识别")
    
    # Agent - 阿里云通义千问
    agent_config = AgentConfig(
        backend=AgentBackend.ALIYUN,
        model="qwen-turbo",
        aliyun_dashscope_api_key=dashscope_api_key,
        system_prompt="你是一个语音助手，请用简洁的中文回答。"
    )
    agent = Agent(agent_config)
    print("✓ 阿里云通义千问")
    
    # TTS
    tts_config = TTSConfig(
        voice="zh",
        rate=150
    )
    tts = TextToSpeech(tts_config)
    print("✓ 文字转语音")
    
    # OLED (可选)
    oled = None
    try:
        oled_config = OLEDConfig(
            i2c_bus=int(os.getenv("OLED_I2C_BUS", "1")),
            i2c_address=int(os.getenv("OLED_I2C_ADDRESS", "0x3C"), 16),
            width=int(os.getenv("OLED_WIDTH", "128")),
            height=int(os.getenv("OLED_HEIGHT", "64"))
        )
        oled = OLED(oled_config)
        oled.show_status("Ready", "语音助手已就绪")
        print("✓ OLED 显示")
    except Exception as e:
        print(f"⚠ OLED 初始化失败：{e}")
    
   
    
    print("\n" + "=" * 50)
    print("开始对话 (按 Ctrl+C 退出)")
    print("=" * 50)
    
    try:
        while True:
            # 显示状态
            if oled:
                oled.show_status("Listening", "正在听...")
            
            print("\n🎤 正在听...")
            
            # 录音
            audio_data = audio_input.record(duration=5)
            
            # 显示状态
            if oled:
                oled.show_status("Thinking", "正在思考...")
            
            print("🔍 识别中...")
            
            # 语音转文本
            text, error = stt.transcribe_bytes(audio_data)
            
            if error:
                print(f"❌ 识别失败：{error}")
                if oled:
                    oled.show_status("Error", error[:16])
                continue
            
            if not text or len(text.strip()) == 0:
                print("⚠ 未检测到语音")
                continue
            
            print(f"👤 您：{text}")
            
            # AI 响应
            response = agent.chat(text)
            
            if not response.success:
                print(f"❌ AI 失败：{response.error}")
                if oled:
                    oled.show_status("Error", response.error[:16])
                continue
            
            ai_text = response.text
            print(f"🤖 助手：{ai_text}")
            
            # 显示状态
            if oled:
                oled.show_status("Speaking", ai_text[:16])
            
            # 文字转语音
            tts.speak(ai_text)
            
            # 显示状态
            if oled:
                oled.show_status("Done", "完成")
            
            print("✓ 完成")
            
    except KeyboardInterrupt:
        print("\n\n👋 再见！")
        if oled:
            oled.show_status("Bye", "再见！")
            time.sleep(2)
            oled.clear()


if __name__ == "__main__":
    main()
