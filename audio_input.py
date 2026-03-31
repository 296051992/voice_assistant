"""
音频输入模块 - 负责麦克风录音和音频捕获
"""

import pyaudio
import wave
import numpy as np
import threading
from typing import Optional, Callable
from dataclasses import dataclass
from enum import Enum


class AudioState(Enum):
    IDLE = "idle"
    RECORDING = "recording"
    STOPPED = "stopped"


@dataclass
class AudioConfig:
    """音频配置"""
    sample_rate: int = 16000  # 16kHz 适合语音识别
    channels: int = 1          # 单声道
    chunk_size: int = 1024     # 每次读取的帧数
    format: int = pyaudio.paInt16
    silence_threshold: float = 0.01  # 静音检测阈值
    silence_duration: float = 1.5    # 静音持续时间 (秒) 触发停止


class AudioInput:
    """音频输入类 - 处理麦克风录音"""
    
    def __init__(self, config: Optional[AudioConfig] = None):
        self.config = config or AudioConfig()
        self.audio = pyaudio.PyAudio()
        self.stream: Optional[pyaudio.Stream] = None
        self.state = AudioState.IDLE
        self._stop_event = threading.Event()
        self._record_thread: Optional[threading.Thread] = None
        
        # 回调函数
        self.on_speech_start: Optional[Callable] = None
        self.on_speech_end: Optional[Callable] = None
        
    def list_devices(self) -> list:
        """列出所有可用的音频输入设备"""
        devices = []
        for i in range(self.audio.get_device_count()):
            info = self.audio.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                devices.append({
                    'index': i,
                    'name': info['name'],
                    'channels': info['maxInputChannels'],
                    'sample_rate': int(info['defaultSampleRate'])
                })
        return devices
    
    def start_recording(self, device_index: int = None) -> bool:
        """开始录音"""
        if self.state == AudioState.RECORDING:
            return False
            
        try:
            self.stream = self.audio.open(
                format=self.config.format,
                channels=self.config.channels,
                rate=self.config.sample_rate,
                input=True,
                input_device_index=device_index,
                frames_per_buffer=self.config.chunk_size
            )
            self.state = AudioState.RECORDING
            self._stop_event.clear()
            
            self._record_thread = threading.Thread(target=self._record_loop)
            self._record_thread.start()
            
            if self.on_speech_start:
                self.on_speech_start()
                
            return True
            
        except Exception as e:
            print(f"录音启动失败：{e}")
            return False
    
    def stop_recording(self) -> Optional[bytes]:
        """停止录音并返回音频数据"""
        self._stop_event.set()
        self.state = AudioState.STOPPED
        
        if self._record_thread:
            self._record_thread.join(timeout=2.0)
            
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
            
        self.state = AudioState.IDLE
        return self._get_recorded_data()
    
    def _record_loop(self):
        """录音循环 - 检测静音自动停止"""
        silence_frames = 0
        max_silence_frames = int(
            self.config.silence_duration * 
            self.config.sample_rate / 
            self.config.chunk_size
        )
        
        while not self._stop_event.is_set():
            try:
                data = self.stream.read(self.config.chunk_size, exception_on_overflow=False)
                audio_data = np.frombuffer(data, dtype=np.int16)
                
                # 检测音量
                rms = np.sqrt(np.mean(audio_data.astype(float) ** 2))
                normalized = rms / 32768.0  # 归一化到 0-1
                
                if normalized < self.config.silence_threshold:
                    silence_frames += 1
                    if silence_frames >= max_silence_frames:
                        self._stop_event.set()
                        if self.on_speech_end:
                            self.on_speech_end()
                        break
                else:
                    silence_frames = 0
                    
            except Exception as e:
                print(f"录音错误：{e}")
                break
    
    def _get_recorded_data(self) -> Optional[bytes]:
        """获取录音数据 (简化版本，实际使用需要缓存)"""
        # 注意：这个简化版本直接返回 None
        # 完整版本需要实现音频数据缓存
        return None
    
    def record_to_file(self, filename: str, duration: float = 5.0) -> str:
        """录制指定时长的音频并保存到文件"""
        frames = []
        
        self.stream = self.audio.open(
            format=self.config.format,
            channels=self.config.channels,
            rate=self.config.sample_rate,
            input=True,
            frames_per_buffer=self.config.chunk_size
        )
        
        total_frames = int(self.config.sample_rate / self.config.chunk_size * duration)
        
        for _ in range(total_frames):
            data = self.stream.read(self.config.chunk_size)
            frames.append(data)
        
        self.stream.stop_stream()
        self.stream.close()
        
        # 保存为 WAV 文件
        with wave.open(filename, 'wb') as wf:
            wf.setnchannels(self.config.channels)
            wf.setsampwidth(self.audio.get_sample_size(self.config.format))
            wf.setframerate(self.config.sample_rate)
            wf.writeframes(b''.join(frames))
        
        return filename
    
    def cleanup(self):
        """清理资源"""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        self.audio.terminate()


# 便捷函数
def record_audio(duration: float = 5.0, output_file: str = "recording.wav") -> str:
    """快速录制音频"""
    audio = AudioInput()
    filename = audio.record_to_file(output_file, duration)
    audio.cleanup()
    return filename


if __name__ == "__main__":
    # 测试音频设备
    audio = AudioInput()
    print("可用音频输入设备:")
    for dev in audio.list_devices():
        print(f"  [{dev['index']}] {dev['name']}")
    audio.cleanup()
