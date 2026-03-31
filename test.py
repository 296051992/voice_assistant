#!/usr/bin/env python3
"""
快速测试脚本 - 测试各模块功能
"""

import sys
import time


def test_audio():
    """测试音频模块"""
    print("\n=== 测试音频输入 ===")
    try:
        from audio_input import AudioInput
        
        audio = AudioInput()
        devices = audio.list_devices()
        
        print(f"找到 {len(devices)} 个音频输入设备:")
        for dev in devices:
            print(f"  [{dev['index']}] {dev['name']}")
        
        if devices:
            print("\n录制 3 秒测试音频...")
            audio.record_to_file("test_audio.wav", duration=3.0)
            print("✓ 录音完成：test_audio.wav")
        
        audio.cleanup()
        return True
        
    except Exception as e:
        print(f"✗ 音频测试失败：{e}")
        return False


def test_stt():
    """测试 STT 模块"""
    print("\n=== 测试 STT ===")
    try:
        from stt import SpeechToText, STTConfig, STTEngine
        
        stt = SpeechToText(STTConfig(engine=STTEngine.GOOGLE, language="zh-CN"))
        
        # 如果有录音文件，测试转录
        import os
        if os.path.exists("test_audio.wav"):
            print("转录测试录音...")
            text, error = stt.transcribe_file("test_audio.wav")
            if text:
                print(f"✓ 识别结果：{text}")
            else:
                print(f"✗ 识别失败：{error}")
        else:
            print("无录音文件，跳过文件测试")
        
        return True
        
    except Exception as e:
        print(f"✗ STT 测试失败：{e}")
        return False


def test_agent():
    """测试 Agent 模块"""
    print("\n=== 测试 Agent ===")
    try:
        from agent import Agent, AgentConfig, AgentBackend
        
        agent = Agent(AgentConfig(backend=AgentBackend.MOCK))
        
        test_messages = [
            "你好",
            "今天天气怎么样？",
            "讲个笑话"
        ]
        
        for msg in test_messages:
            print(f"\n用户：{msg}")
            response = agent.chat(msg)
            if response.success:
                print(f"助手：{response.text}")
            else:
                print(f"错误：{response.error}")
        
        return True
        
    except Exception as e:
        print(f"✗ Agent 测试失败：{e}")
        return False


def test_tts():
    """测试 TTS 模块"""
    print("\n=== 测试 TTS ===")
    try:
        from tts import TextToSpeech, TTSConfig, TTSEngine
        
        tts = TextToSpeech(TTSConfig(engine=TTSEngine.PYTTSX3, language="zh"))
        
        test_texts = [
            "你好，测试语音输出",
            "这是一段测试文本"
        ]
        
        for text in test_texts:
            print(f"朗读：{text}")
            tts.speak(text)
            time.sleep(0.5)
        
        return True
        
    except Exception as e:
        print(f"✗ TTS 测试失败：{e}")
        return False


def test_oled():
    """测试 OLED 模块"""
    print("\n=== 测试 OLED ===")
    try:
        from oled import OLEDDisplay, DisplayConfig, DisplayState
        
        display = OLEDDisplay(DisplayConfig(i2c_bus=1, i2c_address=0x3C))
        
        if display.init():
            print("✓ OLED 初始化成功")
            
            print("\n测试各状态显示...")
            for state in DisplayState:
                display.set_state(state)
                print(f"  显示：{state.value}")
                time.sleep(1)
            
            display.cleanup()
            print("✓ OLED 测试完成")
            return True
        else:
            print("✗ OLED 初始化失败 (可能是硬件未连接)")
            return False
        
    except Exception as e:
        print(f"✗ OLED 测试失败：{e}")
        return False


def test_all():
    """测试所有模块"""
    print("=" * 50)
    print("AI 语音终端 - 模块测试")
    print("=" * 50)
    
    results = {
        "音频": test_audio(),
        "STT": test_stt(),
        "Agent": test_agent(),
        "TTS": test_tts(),
        "OLED": test_oled()
    }
    
    print("\n" + "=" * 50)
    print("测试结果汇总:")
    print("=" * 50)
    
    for module, passed in results.items():
        status = "✓" if passed else "✗"
        print(f"  {status} {module}")
    
    all_passed = all(results.values())
    print("\n" + ("✓ 全部通过!" if all_passed else "✗ 部分失败"))
    
    return all_passed


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="模块测试")
    parser.add_argument("--module", choices=["audio", "stt", "agent", "tts", "oled", "all"],
                        default="all", help="测试指定模块")
    args = parser.parse_args()
    
    tests = {
        "audio": test_audio,
        "stt": test_stt,
        "agent": test_agent,
        "tts": test_tts,
        "oled": test_oled,
        "all": test_all
    }
    
    success = tests[args.module]()
    sys.exit(0 if success else 1)
