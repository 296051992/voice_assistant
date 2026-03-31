"""
TTS 模块 - Text-to-Speech 文本转语音
支持多种引擎：pyttsx3 (离线), gTTS (在线), Edge TTS 等
"""

from typing import Optional, Callable
from dataclasses import dataclass
from enum import Enum
import os
import tempfile


class TTSEngine(Enum):
    """支持的 TTS 引擎"""
    PYTTSX3 = "pyttsx3"      # 离线，系统语音
    GTTS = "gtts"            # 在线，Google TTS
    EDGE = "edge"            # 在线，Microsoft Edge TTS
    MOCK = "mock"            # 模拟 (测试用)


@dataclass
class TTSConfig:
    """TTS 配置"""
    engine: TTSEngine = TTSEngine.PYTTSX3
    language: str = "zh"      # 中文
    rate: int = 150           # 语速 (pyttsx3)
    volume: float = 1.0       # 音量 (0.0-1.0)
    voice: str = ""           # 指定语音 (可选)


class TextToSpeech:
    """文本转语音类"""
    
    def __init__(self, config: Optional[TTSConfig] = None):
        self.config = config or TTSConfig()
        self._engine = None
        self._init_engine()
        
        # 回调
        self.on_speak_start: Optional[Callable] = None
        self.on_speak_end: Optional[Callable] = None
    
    def _init_engine(self):
        """初始化 TTS 引擎"""
        if self.config.engine == TTSEngine.PYTTSX3:
            try:
                import pyttsx3
                self._engine = pyttsx3.init()
                self._engine.setProperty('rate', self.config.rate)
                self._engine.setProperty('volume', self.config.volume)
                
                # 设置中文语音
                if self.config.language == "zh":
                    voices = self._engine.getProperty('voices')
                    for voice in voices:
                        if 'chinese' in voice.name.lower() or 'zh' in voice.id.lower():
                            self._engine.setProperty('voice', voice.id)
                            break
                            
            except ImportError:
                print("警告：pyttsx3 未安装，切换到模拟模式")
                self.config.engine = TTSEngine.MOCK
                
        elif self.config.engine == TTSEngine.GTTS:
            try:
                from gtts import gTTS
                self._gtts = gTTS
            except ImportError:
                print("警告：gTTS 未安装，切换到模拟模式")
                self.config.engine = TTSEngine.MOCK
    
    def speak(self, text: str, block: bool = True) -> bool:
        """
        朗读文本
        block: True=阻塞直到播放完成，False=异步播放
        """
        if not text:
            return False
            
        if self.on_speak_start:
            self.on_speak_start()
        
        try:
            if self.config.engine == TTSEngine.PYTTSX3:
                self._speak_pyttsx3(text, block)
            elif self.config.engine == TTSEngine.GTTS:
                self._speak_gtts(text, block)
            elif self.config.engine == TTSEngine.EDGE:
                self._speak_edge(text, block)
            elif self.config.engine == TTSEngine.MOCK:
                self._speak_mock(text, block)
            else:
                return False
            
            if self.on_speak_end:
                self.on_speak_end()
                
            return True
            
        except Exception as e:
            print(f"TTS 错误：{e}")
            return False
    
    def _speak_pyttsx3(self, text: str, block: bool):
        """使用 pyttsx3 朗读"""
        self._engine.say(text)
        if block:
            self._engine.runAndWait()
        else:
            # 异步播放需要单独线程
            import threading
            thread = threading.Thread(target=self._engine.runAndWait)
            thread.start()
    
    def _speak_gtts(self, text: str, block: bool):
        """使用 gTTS 朗读"""
        tts = self._gtts(text=text, lang=self.config.language)
        
        # 保存临时文件
        with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
            temp_file = f.name
        
        try:
            tts.save(temp_file)
            self._play_audio_file(temp_file, block)
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
    
    def _speak_edge(self, text: str, block: bool):
        """使用 Edge TTS 朗读"""
        try:
            import asyncio
            import edge_tts
            import pygame
            
            # 临时文件
            with tempfile.NamedTemporaryFile(suffix='.mp3', delete=False) as f:
                temp_file = f.name
            
            async def generate():
                communicate = edge_tts.Communicate(text, "zh-CN-XiaoxiaoNeural")
                await communicate.save(temp_file)
            
            asyncio.run(generate())
            self._play_audio_file(temp_file, block)
            
            if os.path.exists(temp_file):
                os.unlink(temp_file)
                
        except ImportError:
            print("Edge TTS 需要：pip install edge-tts pygame")
            self._speak_mock(text, block)
    
    def _speak_mock(self, text: str, block: bool):
        """模拟朗读 (测试用)"""
        print(f"[TTS 模拟] 朗读：{text[:50]}...")
        import time
        # 估算播放时间 (约 15 字/秒)
        duration = len(text) / 15
        if block:
            time.sleep(min(duration, 3))  # 最多等待 3 秒
    
    def _play_audio_file(self, filepath: str, block: bool):
        """播放音频文件"""
        try:
            # 尝试使用 pygame
            try:
                import pygame
                pygame.mixer.init()
                pygame.mixer.music.load(filepath)
                pygame.mixer.music.play()
                if block:
                    while pygame.mixer.music.get_busy():
                        pygame.time.Clock().tick(10)
                return
            except ImportError:
                pass
            
            # 尝试使用 aplay (Linux)
            import subprocess
            cmd = ["aplay", filepath] if filepath.endswith('.wav') else ["ffplay", "-nodisp", "-autoexit", filepath]
            if block:
                subprocess.run(cmd, check=True)
            else:
                subprocess.Popen(cmd)
                
        except Exception as e:
            print(f"音频播放失败：{e}")
    
    def list_voices(self) -> list:
        """列出可用语音"""
        if self.config.engine == TTSEngine.PYTTSX3 and self._engine:
            return [
                {"id": v.id, "name": v.name, "languages": v.languages}
                for v in self._engine.getProperty('voices')
            ]
        return []
    
    def set_voice(self, voice_id: str):
        """设置语音"""
        if self.config.engine == TTSEngine.PYTTSX3 and self._engine:
            self._engine.setProperty('voice', voice_id)
            self.config.voice = voice_id
    
    def set_rate(self, rate: int):
        """设置语速"""
        if self.config.engine == TTSEngine.PYTTSX3 and self._engine:
            self._engine.setProperty('rate', rate)
            self.config.rate = rate
    
    def set_volume(self, volume: float):
        """设置音量"""
        if self.config.engine == TTSEngine.PYTTSX3 and self._engine:
            self._engine.setProperty('volume', max(0.0, min(1.0, volume)))
            self.config.volume = volume


# 便捷函数
def quick_speak(text: str, language: str = "zh"):
    """快速朗读"""
    config = TTSConfig(language=language)
    tts = TextToSpeech(config)
    tts.speak(text)


if __name__ == "__main__":
    # 测试 TTS
    tts = TextToSpeech()
    print(f"TTS 引擎：{tts.config.engine.value}")
    
    if tts.config.engine == TTSEngine.PYTTSX3:
        print("\n可用语音:")
        for v in tts.list_voices():
            print(f"  {v['id']}: {v['name']}")
    
    print("\n朗读测试...")
    tts.speak("你好，我是语音助手，很高兴为您服务！")
