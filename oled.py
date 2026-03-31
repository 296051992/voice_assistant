"""
OLED 显示模块 - SH1106 1.3 寸 I2C 屏幕
显示状态和文本信息
"""

from typing import Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import time


class DisplayState(Enum):
    """显示状态"""
    READY = "Ready"
    LISTENING = "Listening"
    THINKING = "Thinking"
    SPEAKING = "Speaking"
    DONE = "Done"
    ERROR = "Error"


@dataclass
class DisplayConfig:
    """显示配置"""
    i2c_bus: int = 1          # I2C 总线号
    i2c_address: int = 0x3C   # SH1106 默认地址
    width: int = 128          # 屏幕宽度
    height: int = 64          # 屏幕高度
    rotation: int = 0         # 旋转角度
    contrast: int = 128       # 对比度 (0-255)


# 状态图标 (简单的 ASCII/字符艺术)
STATE_ICONS = {
    DisplayState.READY: [
        "┌────────┐",
        "│  READY │",
        "│   ✓    │",
        "└────────┘"
    ],
    DisplayState.LISTENING: [
        "┌────────┐",
        "│ LISTEN │",
        "│  ◉◉◉   │",
        "└────────┘"
    ],
    DisplayState.THINKING: [
        "┌────────┐",
        "│THINKING│",
        "│  ⋯⋯⋯   │",
        "└────────┘"
    ],
    DisplayState.SPEAKING: [
        "┌────────┐",
        "│SPEAKING│",
        "│  ══►   │",
        "└────────┘"
    ],
    DisplayState.DONE: [
        "┌────────┐",
        "│  DONE  │",
        "│   ✓    │",
        "└────────┘"
    ],
    DisplayState.ERROR: [
        "┌────────┐",
        "│ ERROR  │",
        "│   ✗    │",
        "└────────┘"
    ]
}


class OLEDDisplay:
    """OLED 显示类"""
    
    def __init__(self, config: Optional[DisplayConfig] = None):
        self.config = config or DisplayConfig()
        self.device = None
        self._initialized = False
        
        # 当前显示内容
        self._current_state: Optional[DisplayState] = None
        self._current_text: str = ""
        
    def init(self) -> bool:
        """初始化 OLED 设备"""
        try:
            from luma.core.interface.serial import i2c
            from luma.oled.device import sh1106
            
            serial = i2c(
                port=self.config.i2c_bus, 
                address=self.config.i2c_address
            )
            
            self.device = sh1106(
                serial, 
                width=self.config.width, 
                height=self.config.height,
                rotate=self.config.rotation
            )
            
            self.device.contrast(self.config.contrast)
            self._initialized = True
            
            # 清屏测试
            self.clear()
            time.sleep(0.1)
            
            return True
            
        except ImportError:
            print("警告：luma.oled 未安装，使用模拟模式")
            print("安装：pip install luma.oled")
            return False
        except Exception as e:
            print(f"OLED 初始化失败：{e}")
            print("检查：I2C 是否启用，设备地址是否正确")
            return False
    
    def clear(self):
        """清屏"""
        if self._initialized and self.device:
            self.device.clear()
        else:
            print("[OLED 模拟] 清屏")
        self._current_state = None
        self._current_text = ""
    
    def set_state(self, state: DisplayState, text: str = ""):
        """
        设置显示状态
        text: 可选的附加文本 (如识别结果)
        """
        self._current_state = state
        self._current_text = text
        self._render()
    
    def _render(self):
        """渲染当前显示内容"""
        if not self._initialized:
            self._render_mock()
            return
        
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            # 创建图像
            image = Image.new('1', (self.device.width, self.device.height))
            draw = ImageDraw.Draw(image)
            
            # 绘制状态图标
            if self._current_state:
                icon = STATE_ICONS.get(self._current_state, [])
                y_offset = 2
                for line in icon:
                    draw.text((2, y_offset), line, fill=1)
                    y_offset += 12
            
            # 绘制附加文本 (滚动显示长文本)
            if self._current_text:
                text_y = 52
                # 截断或换行
                max_chars = 16
                display_text = self._current_text[:max_chars]
                if len(self._current_text) > max_chars:
                    display_text = self._current_text[:max_chars-3] + "..."
                draw.text((2, text_y), display_text, fill=1)
            
            # 显示
            self.device.display(image)
            
        except Exception as e:
            print(f"渲染失败：{e}")
            self._render_mock()
    
    def _render_mock(self):
        """模拟渲染 (当 OLED 不可用时)"""
        state_str = self._current_state.value if self._current_state else "None"
        text_str = f" - {self._current_text}" if self._current_text else ""
        print(f"[OLED 模拟] {state_str}{text_str}")
    
    def show_text(self, text: str, duration: float = 2.0):
        """显示文本指定时长"""
        old_state = self._current_state
        old_text = self._current_text
        
        self._current_state = None  # 清除状态图标
        self._current_text = text
        self._render()
        
        time.sleep(duration)
        
        # 恢复
        self._current_state = old_state
        self._current_text = old_text
        self._render()
    
    def animate_thinking(self, cycles: int = 3):
        """思考动画效果"""
        if not self._initialized:
            print("[OLED 模拟] Thinking 动画...")
            return
        
        try:
            from PIL import Image, ImageDraw
            
            for i in range(cycles):
                image = Image.new('1', (self.device.width, self.device.height))
                draw = ImageDraw.Draw(image)
                
                # 绘制动画点
                dots = "⋅" * (i % 4) + " " * (3 - i % 4)
                draw.text((2, 2), "THINKING", fill=1)
                draw.text((2, 14), dots, fill=1)
                
                self.device.display(image)
                time.sleep(0.3)
            
            # 恢复状态
            self._render()
            
        except Exception as e:
            print(f"动画失败：{e}")
    
    def progress_bar(self, percent: float, text: str = ""):
        """显示进度条"""
        if not self._initialized:
            print(f"[OLED 模拟] 进度：{percent:.0f}% {text}")
            return
        
        try:
            from PIL import Image, ImageDraw
            
            image = Image.new('1', (self.device.width, self.device.height))
            draw = ImageDraw.Draw(image)
            
            # 进度条背景
            draw.rectangle((2, 30, 126, 40), outline=1)
            
            # 进度条填充
            bar_width = int(122 * min(1.0, max(0.0, percent)))
            draw.rectangle((4, 32, 4 + bar_width, 38), fill=1)
            
            # 百分比文本
            draw.text((2, 10), f"{percent:.0f}%", fill=1)
            if text:
                draw.text((2, 45), text[:15], fill=1)
            
            self.device.display(image)
            
        except Exception as e:
            print(f"进度条失败：{e}")
    
    def cleanup(self):
        """清理资源"""
        if self._initialized and self.device:
            try:
                self.device.cleanup()
            except:
                pass
        self._initialized = False


# 便捷函数
def quick_display(message: str, duration: float = 2.0):
    """快速显示消息"""
    display = OLEDDisplay()
    if display.init():
        display.show_text(message, duration)
        display.cleanup()
    else:
        print(f"[显示] {message}")


if __name__ == "__main__":
    # 测试 OLED
    display = OLEDDisplay()
    
    if display.init():
        print("OLED 初始化成功!")
        
        # 测试各状态
        for state in DisplayState:
            print(f"显示：{state.value}")
            display.set_state(state)
            time.sleep(1.5)
        
        display.cleanup()
    else:
        print("OLED 初始化失败，使用模拟模式")
        
        # 模拟测试
        for state in DisplayState:
            display.set_state(state, "测试文本")
            time.sleep(1)
