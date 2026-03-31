#!/usr/bin/env python3
"""
快速测试脚本 - 验证 Google 支持
"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

print("=" * 60)
print("🧪 Google 支持测试")
print("=" * 60)

# 测试 1: 导入模块
print("\n[1/5] 测试模块导入...")
try:
    from stt import SpeechToText, STTConfig, STTEngine
    from agent import Agent, AgentConfig, AgentBackend
    print("  ✅ 模块导入成功")
except Exception as e:
    print(f"  ❌ 模块导入失败：{e}")
    sys.exit(1)

# 测试 2: 检查 Google STT 引擎
print("\n[2/5] 测试 Google STT 引擎...")
try:
    assert STTEngine.GOOGLE.value == "google"
    print("  ✅ Google STT 引擎存在")
except Exception as e:
    print(f"  ❌ Google STT 引擎不存在：{e}")
    sys.exit(1)

# 测试 3: 检查 Google Agent 后端
print("\n[3/5] 测试 Google Agent 后端...")
try:
    assert AgentBackend.GOOGLE.value == "google"
    print("  ✅ Google Agent 后端存在")
except Exception as e:
    print(f"  ❌ Google Agent 后端不存在：{e}")
    sys.exit(1)

# 测试 4: 初始化 Google STT
print("\n[4/5] 测试 Google STT 初始化...")
try:
    stt_config = STTConfig(engine=STTEngine.GOOGLE)
    stt = SpeechToText(stt_config)
    print(f"  ✅ Google STT 初始化成功")
    print(f"     引擎：{stt.config.engine.value}")
    print(f"     语言：{stt.config.language}")
except Exception as e:
    print(f"  ❌ Google STT 初始化失败：{e}")
    sys.exit(1)

# 测试 5: 初始化 Google Agent
print("\n[5/5] 测试 Google Agent 初始化...")
try:
    api_key = os.getenv("GOOGLE_API_KEY", "")
    
    if not api_key:
        print("  ⚠️  未设置 GOOGLE_API_KEY，使用 Mock 模式测试")
        agent_config = AgentConfig(backend=AgentBackend.MOCK)
    else:
        print(f"  ✅ 检测到 GOOGLE_API_KEY")
        agent_config = AgentConfig(
            backend=AgentBackend.GOOGLE,
            google_api_key=api_key,
            model="gemini-2.0-flash-exp"
        )
    
    agent = Agent(agent_config)
    print(f"  ✅ Agent 初始化成功")
    print(f"     后端：{agent.config.backend.value}")
    
    if agent.config.backend == AgentBackend.GOOGLE:
        print(f"     模型：{agent.config.model}")
    
except Exception as e:
    print(f"  ❌ Agent 初始化失败：{e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 测试 6: 快速对话测试 (Mock 模式)
print("\n[6/6] 测试对话功能...")
try:
    test_message = "你好"
    response = agent.chat(test_message)
    
    if response.success:
        print(f"  ✅ 对话测试成功")
        print(f"     输入：{test_message}")
        print(f"     输出：{response.text}")
    else:
        print(f"  ❌ 对话测试失败：{response.error}")
        sys.exit(1)
except Exception as e:
    print(f"  ❌ 对话测试异常：{e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# 总结
print("\n" + "=" * 60)
print("✅ 所有测试通过！")
print("=" * 60)
print("\n📝 下一步：")
print("   1. 运行 Mock 版本：venv/bin/python main_mock.py")
print("   2. 配置 API Key 后运行：venv/bin/python main_google.py")
print("\n📚 文档：")
print("   - GOOGLE_GUIDE.md")
print("   - COMPARISON.md")
print("=" * 60)
