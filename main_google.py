#!/usr/bin/env python3
"""
语音助手 - Google 版本
使用 Google STT (免费) + Google Gemini
"""

import os
import sys
import time
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

from stt import SpeechToText, STTConfig, STTEngine
from agent import Agent, AgentConfig, AgentBackend
from tts import TextToSpeech, TTSConfig, TTSEngine
from oled_display import OLEDDisplay, DisplayConfig


def main():
    print("=" * 50)
    print("🎤 语音助手 - Google 版本")
    print("=" * 50)
    
    # ========== 配置 ==========
    
    # STT 配置 - 使用 Google (免费)
    stt_config = STTConfig(
        engine=STTEngine.GOOGLE,
        language="zh-CN",
        timeout=5,
        phrase_timeout=3
    )
    
    # Agent 配置 - 使用 Google Gemini
    agent_config = AgentConfig(
        backend=AgentBackend.GOOGLE,
        google_api_key=os.getenv("GOOGLE_API_KEY", ""),
        model=os.getenv("GOOGLE_MODEL", "gemini-2.0-flash-exp"),
        max_tokens=500,
        temperature=0.7,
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
    
    print("\n[2/4] 初始化 AI 对话 (Google Gemini)...")
    if not agent_config.google_api_key:
        print("  ⚠️  警告：未设置 GOOGLE_API_KEY")
        print("  💡 获取 API Key：https://makersuite.google.com/app/apikey")
        print("  📝 设置环境变量：export GOOGLE_API_KEY=your_key")
        print("  📝 或在 .env 文件中添加：GOOGLE_API_KEY=your_key")
        print("\n  继续使用 MOCK 模式进行测试...")
        agent_config.backend = AgentBackend.MOCK
    agent = Agent(agent_config)
    print(f"  ✅ 后端：{agent_config.backend.value}")
    if agent_config.backend == AgentBackend.GOOGLE:
        print(f"  ✅ 模型：{agent_config.model}")
    
    print("\n[3/4] 初始化语音合成 (eSpeak)...")
    tts = TextToSpeech(tts_config)
    print(f"  ✅ 引擎：{tts_config.engine.value}")
    
    print("\n[4/4] 初始化 OLED 显示...")
    display = OLEDDisplay(display_config)
    if display.enabled:
        display.show_text("语音助手", "准备就绪")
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
            
            # AI 对话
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
