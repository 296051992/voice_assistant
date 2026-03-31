#!/usr/bin/env python3
"""
快速测试脚本 - 验证 Google 支持 (简化版)
"""

import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv()

print("=" * 60)
print("🧪 Google 支持测试 (简化版)")
print("=" * 60)

# 测试 1: 检查代码中的 Google 支持
print("\n[1/3] 检查 Agent 模块...")
try:
    with open("agent.py", "r", encoding="utf-8") as f:
        content = f.read()
        
    checks = [
        ("GOOGLE = \"google\"", "Google 后端枚"),
        ("google_api_key", "Google API Key 配置"),
        ("def _chat_google", "Google 对话方法"),
        ("generativelanguage.googleapis.com", "Google API 端点"),
    ]
    
    all_ok = True
    for check, desc in checks:
        if check in content:
            print(f"  ✅ {desc}")
        else:
            print(f"  ❌ {desc} 未找到")
            all_ok = False
    
    if not all_ok:
        print("  ❌ Agent 模块检查失败")
        sys.exit(1)
    else:
        print("  ✅ Agent 模块检查通过")
        
except Exception as e:
    print(f"  ❌ 读取 agent.py 失败：{e}")
    sys.exit(1)

# 测试 2: 检查 STT 模块
print("\n[2/3] 检查 STT 模块...")
try:
    with open("stt.py", "r", encoding="utf-8") as f:
        content = f.read()
        
    checks = [
        ("GOOGLE = \"google\"", "Google STT 引擎"),
        ("recognize_google", "Google 识别方法"),
    ]
    
    all_ok = True
    for check, desc in checks:
        if check in content:
            print(f"  ✅ {desc}")
        else:
            print(f"  ❌ {desc} 未找到")
            all_ok = False
    
    if not all_ok:
        print("  ❌ STT 模块检查失败")
        sys.exit(1)
    else:
        print("  ✅ STT 模块检查通过")
        
except Exception as e:
    print(f"  ❌ 读取 stt.py 失败：{e}")
    sys.exit(1)

# 测试 3: 检查主程序文件
print("\n[3/3] 检查主程序文件...")
try:
    files = [
        ("main_google.py", "Google 版本"),
        ("main_mock.py", "Mock 测试版本"),
        ("GOOGLE_GUIDE.md", "Google 指南"),
        ("COMPARISON.md", "版本对比"),
    ]
    
    all_ok = True
    for filename, desc in files:
        if os.path.exists(filename):
            print(f"  ✅ {desc} ({filename})")
        else:
            print(f"  ❌ {desc} ({filename}) 不存在")
            all_ok = False
    
    if not all_ok:
        print("  ❌ 文件检查失败")
        sys.exit(1)
    else:
        print("  ✅ 文件检查通过")
        
except Exception as e:
    print(f"  ❌ 文件检查失败：{e}")
    sys.exit(1)

# 检查环境变量
print("\n[环境变量检查]")
api_key = os.getenv("GOOGLE_API_KEY", "")
if api_key:
    print(f"  ✅ GOOGLE_API_KEY 已设置 (长度: {len(api_key)})")
else:
    print(f"  ⚠️  GOOGLE_API_KEY 未设置")

# 总结
print("\n" + "=" * 60)
print("✅ 所有检查通过！Google 支持已添加")
print("=" * 60)
print("\n📝 下一步：")
print("   1. 安装依赖：")
print("      venv/bin/pip install SpeechRecognition --timeout 300")
print("\n   2. 配置 API Key (在 .env 文件中):")
print("      GOOGLE_API_KEY=AIzaSy...")
print("\n   3. 运行测试版本：")
print("      venv/bin/python main_mock.py")
print("\n   4. 配置后运行完整版：")
print("      venv/bin/python main_google.py")
print("\n📚 文档：")
print("   - GOOGLE_GUIDE.md")
print("   - COMPARISON.md")
print("   - GOOGLE_ADDED.md")
print("=" * 60)
