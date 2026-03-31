"""
STT 模块 - Speech-to-Text 语音转文本
支持多种引擎：Google, Vosk (离线), Whisper 等
"""

import speech_recognition as sr
from typing import Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import os


class STTEngine(Enum):
    """支持的 STT 引擎"""
    GOOGLE = "google"           # 在线，免费，需要网络
    VOSK = "vosk"              # 离线，需要下载模型
    WHISPER = "whisper"        # 离线/在线，准确率高
    SPHINX = "sphinx"          # 离线，CMU Sphinx
    ALIYUN = "aliyun"          # 阿里云语音识别


@dataclass
class STTConfig:
    """STT 配置"""
    engine: STTEngine = STTEngine.GOOGLE
    language: str = "zh-CN"     # 中文
    vosk_model_path: str = "./vosk-model-small-cn"  # Vosk 模型路径
    timeout: int = 5            # 识别超时 (秒)
    phrase_timeout: int = 3     # 短语超时 (秒)
    # 阿里云配置
    aliyun_access_key_id: str = ""
    aliyun_access_key_secret: str = ""
    aliyun_app_key: str = ""
    aliyun_format: str = "wav"
    aliyun_sample_rate: int = 16000


class SpeechToText:
    """语音转文本类"""
    
    def __init__(self, config: Optional[STTConfig] = None):
        self.config = config or STTConfig()
        self.recognizer = sr.Recognizer()
        self.recognizer.energy_threshold = 4000  # 环境噪音阈值
        self.recognizer.dynamic_energy_threshold = True
        
        # Vosk 模型 (延迟加载)
        self._vosk_model = None
        
    def transcribe_file(self, audio_file: str) -> Tuple[Optional[str], str]:
        """
        从音频文件转文本
        返回：(文本，错误信息)
        """
        try:
            with sr.AudioFile(audio_file) as source:
                audio = self.recognizer.record(source)
            return self._recognize(audio)
        except Exception as e:
            return None, f"文件读取失败：{e}"
    
    def transcribe_bytes(self, audio_data: bytes) -> Tuple[Optional[str], str]:
        """
        从音频字节转文本
        返回：(文本，错误信息)
        """
        try:
            audio = sr.AudioData(audio_data, 16000, 2)  # 16kHz, 16bit
            return self._recognize(audio)
        except Exception as e:
            return None, f"音频处理失败：{e}"
    
    def _recognize(self, audio: sr.AudioData) -> Tuple[Optional[str], str]:
        """执行语音识别"""
        try:
            if self.config.engine == STTEngine.GOOGLE:
                text = self.recognizer.recognize_google(
                    audio, 
                    language=self.config.language
                )
                return text, ""
                
            elif self.config.engine == STTEngine.VOSK:
                return self._recognize_vosk(audio)
                
            elif self.config.engine == STTEngine.SPHINX:
                text = self.recognizer.recognize_sphinx(audio)
                return text, ""
                
            elif self.config.engine == STTEngine.ALIYUN:
                return self._recognize_aliyun(audio)
                
            else:
                return None, f"不支持的引擎：{self.config.engine}"
                
        except sr.UnknownValueError:
            return None, "无法识别语音"
        except sr.RequestError as e:
            return None, f"网络请求失败：{e}"
        except Exception as e:
            return None, f"识别失败：{e}"
    
    def _recognize_vosk(self, audio: sr.AudioData) -> Tuple[Optional[str], str]:
        """使用 Vosk 离线识别"""
        try:
            from vosk import Model, KaldiRecognizer
            import json
            
            if self._vosk_model is None:
                if not os.path.exists(self.config.vosk_model_path):
                    return None, f"Vosk 模型不存在：{self.config.vosk_model_path}"
                self._vosk_model = Model(self.config.vosk_model_path)
            
            rec = KaldiRecognizer(self._vosk_model, 16000)
            
            # 获取原始音频数据
            audio_data = audio.get_raw_data()
            
            if rec.AcceptWaveform(audio_data):
                result = json.loads(rec.Result())
                text = result.get("text", "")
            else:
                result = json.loads(rec.PartialResult())
                text = result.get("partial", "")
            
            return text if text else None, ""
            
        except ImportError:
            return None, "Vosk 未安装：pip install vosk"
        except Exception as e:
            return None, f"Vosk 识别失败：{e}"
    
    def _recognize_aliyun(self, audio: sr.AudioData) -> Tuple[Optional[str], str]:
        """使用阿里云语音识别"""
        try:
            import nls
            import base64
            import time
            
            # 获取配置
            access_key_id = self.config.aliyun_access_key_id or os.getenv("ALIYUN_ACCESS_KEY_ID")
            access_key_secret = self.config.aliyun_access_key_secret or os.getenv("ALIYUN_ACCESS_KEY_SECRET")
            app_key = self.config.aliyun_app_key or os.getenv("ALIYUN_APP_KEY")
            
            if not all([access_key_id, access_key_secret, app_key]):
                return None, "阿里云配置不完整，请设置 ALIYUN_ACCESS_KEY_ID, ALIYUN_ACCESS_KEY_SECRET, ALIYUN_APP_KEY"
            
            # 获取音频数据
            audio_data = audio.get_raw_data()
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')
            
            # 创建 NLS 实例
            asr = nls.AsrStreamInput(
                url="wss://nls-gateway-cn-shanghai.aliyuncs.com/ws/v1",
                token="",
                appkey=app_key,
                on_result=lambda message: None,
                on_start=lambda message: None,
                on_stop=lambda message: None,
                on_error=lambda message: None,
                on_close=lambda message: None,
                on_chunk_consume=None
            )
            
            # 发送音频
            asr.start()
            asr.send(audio_data, False)
            asr.stop()
            
            # 等待结果
            time.sleep(1)
            
            # 获取识别结果
            result = asr.get_last_result()
            if result and 'output' in result:
                text = result['output'].strip()
                return text if text else None, ""
            
            return None, "阿里云识别未返回结果"
            
        except ImportError:
            return None, "阿里云 SDK 未安装：pip install alibabacloud-nls"
        except Exception as e:
            return None, f"阿里云识别失败：{e}"
    
    def listen_microphone(self, timeout: int = None) -> Tuple[Optional[str], str]:
        """
        直接从麦克风监听并识别
        返回：(文本，错误信息)
        """
        try:
            with sr.Microphone() as source:
                # 环境噪音校准
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                timeout = timeout or self.config.timeout
                audio = self.recognizer.listen(
                    source, 
                    timeout=timeout,
                    phrase_time_limit=self.config.phrase_timeout
                )
                
            return self._recognize(audio)
            
        except sr.WaitTimeoutError:
            return None, "监听超时"
        except Exception as e:
            return None, f"麦克风错误：{e}"
    
    def set_engine(self, engine: STTEngine):
        """切换 STT 引擎"""
        self.config.engine = engine
        self._vosk_model = None  # 重置 Vosk 模型


# 便捷函数
def quick_transcribe(audio_file: str, language: str = "zh-CN") -> Optional[str]:
    """快速转录音频文件"""
    config = STTConfig(language=language)
    stt = SpeechToText(config)
    text, error = stt.transcribe_file(audio_file)
    if error:
        print(f"STT 错误：{error}")
    return text


if __name__ == "__main__":
    # 测试 STT
    stt = SpeechToText()
    print(f"STT 引擎：{stt.config.engine.value}")
    print("从麦克风监听 (说几句话)...")
    text, error = stt.listen_microphone()
    if text:
        print(f"识别结果：{text}")
    else:
        print(f"错误：{error}")
