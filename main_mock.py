#!/usr/bin/env python3
"""
语音助手 - Mock 版本 (测试用)
使用 Google STT (免费) + Mock AI (模拟响应)
"""

import os
import sys
import time
import random
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from stt import SpeechToText, STTConfig, STTEngine
from agent import Agent, AgentConfig, AgentBackend
from tts import TextToSpeech, TTSConfig, TTSEngine
from oled_display import OLEDDisplay, DisplayConfig


def main():
    print("=" * 50)
    print("🎤 语音助手 - Mock 测试版本")
    print("=" * 50)
    
    # ========== 配置 ==========
    
    # STT 配置 - 使用 Google (免费)
    stt_config = STTConfig(
        engine=STTEngine.GOOGLE,
        language="zh-CN",
        timeout=5,
        phrase_timeout=3
    )
    
    # Agent 配置 - 使用 Mock (模拟)
    agent_config = AgentConfig(
        backend=AgentBackend.MOCK,
        system_prompt="你是一个语音助手，请用简洁的中文回答。"
    )
    
    # TTS 配置 - 使用本地 eSpeak
    tts_config = TTSConfig(
        engine=TTSEngine.ESPEAK,
        language="zh",
        rate=150
    )
    
    # OLED 显示配置
    display_config = DisplayConfig(
        enabled=True,
        width=128,
        height=64
    )
    
    # ========== 初始化 ==========
    
    print("\n[1/4] 初始化语音识别 (Google STT)...")
    stt = SpeechToText(stt_config)
    print(f"  ✅ 引擎：{stt_config.engine.value}")
    
    print("\n[2/4] 初始化 AI 对话 (Mock 模式)...")
    agent = Agent(agent_config)
    print(f"  ✅ 后端：{agent_config.backend.value}")
    print(f"  💡 提示：这是测试模式，AI 响应是模拟的")
    
    print("\n[3/4] 初始化语音合成 (eSpeak)...")
    tts = TextToSpeech(tts_config)
    print(f"  ✅ 引擎：{tts_config.engine.value}")
    
    print("\n[4/4] 初始化 OLED 显示...")
    display = OLEDDisplay(display_config)
    if display.enabled:
        display.show_text("语音助手", "测试模式")
        print("  ✅ OLED 已启用")
    else:
        print("  ⚠️  OLED 未启用")
    
    print("\n" + "=" * 50)
    print("🚀 启动完成！开始对话...")
    print("💡 提示：说 '退出' 或 'quit' 结束")
    print("=" * 50 + "\n")
    
    # ========== 主循环 ==========
    
    try:
        while True:
            # 显示监听状态
            if display.enabled:
                display.show_text("🎤 监听中...", "")
            
            # 监听语音
            print("🎤 监听中...")
            text, error = stt.listen_microphone()
            
            if error:
                print(f"❌ 识别错误：{error}")
                if display.enabled:
                    display.show_text("❌ 错误", error[:10])
                continue
            
            if not text:
                print("⚠️  未识别到语音")
                continue
            
            print(f"👤 您：{text}")
            
            # 检查退出命令
            if text.lower() in ["退出", "quit", "exit", "结束"]:
                print("👋 再见！")
                if display.enabled:
                    display.show_text("👋 再见！", "")
                break
            
            # 显示处理状态
            if display.enabled:
                display.show_text("🤔 思考中...", text[:10])
            
            # AI 对话 (模拟)
            print("🤔 思考中...")
            response = agent.chat(text)
            
            if not response.success:
                print(f"❌ AI 错误：{response.error}")
                if display.enabled:
                    display.show_text("❌ 错误", response.error[:10])
                continue
            
            ai_text = response.text
            print(f"🤖 助手：{ai_text}")
            
            # 显示回答
            if display.enabled:
                display.show_text("🤖 助手", ai_text[:10])
            
            # 语音合成
            print("🔊 播放中...")
            tts.speak(ai_text)
            
            print()  # 空行分隔
            
    except KeyboardInterrupt:
        print("\n\n👋 用户中断，退出...")
    except Exception as e:
        print(f"\n\n❌ 发生错误：{e}")
        import traceback
        traceback.print_exc()
    finally:
        if display.enabled:
            display.clear()
        print("🏁 程序结束")


if __name__ == "__main__":
    main()
