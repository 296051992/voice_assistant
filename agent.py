"""
Agent 模块 - AI 推理和对话处理
支持多种后端：OpenAI, 本地模型，自定义 API 等
"""

from typing import Optional, Dict, Any, List
from dataclasses import dataclass, field
from enum import Enum
import json
import os


class AgentBackend(Enum):
    """支持的 Agent 后端"""
    OPENAI = "openai"           # OpenAI API
    GOOGLE = "google"           # Google Gemini
    ALIYUN = "aliyun"           # 阿里云通义千问
    LOCAL = "local"             # 本地模型 (Ollama 等)
    MOCK = "mock"               # 模拟响应 (测试用)
    CUSTOM = "custom"           # 自定义 API


@dataclass
class AgentConfig:
    """Agent 配置"""
    backend: AgentBackend = AgentBackend.MOCK
    api_key: str = ""           # API Key (OpenAI, Google 等)
    api_url: str = ""           # 自定义 API URL
    model: str = "gpt-3.5-turbo"  # 模型名称
    max_tokens: int = 500       # 最大生成 token 数
    temperature: float = 0.7    # 温度参数
    system_prompt: str = "你是一个语音助手，请用简洁的中文回答。"
    context_window: int = 10    # 上下文对话轮数
    # 阿里云配置
    aliyun_access_key_id: str = ""
    aliyun_access_key_secret: str = ""
    aliyun_dashscope_api_key: str = ""  # 通义千问 API Key
    # Google 配置
    google_api_key: str = ""    # Google API Key


@dataclass
class Message:
    """对话消息"""
    role: str       # "system", "user", "assistant"
    content: str


@dataclass
class AgentResponse:
    """Agent 响应"""
    text: str
    success: bool
    error: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


class Agent:
    """AI Agent 类 - 处理对话推理"""
    
    def __init__(self, config: Optional[AgentConfig] = None):
        self.config = config or AgentConfig()
        self.conversation_history: List[Message] = []
        
        # 初始化系统提示
        self.conversation_history.append(
            Message(role="system", content=self.config.system_prompt)
        )
        
    def chat(self, user_input: str) -> AgentResponse:
        """
        发送用户输入并获取响应
        """
        # 添加用户消息到历史
        self.conversation_history.append(
            Message(role="user", content=user_input)
        )
        
        # 限制上下文窗口
        if len(self.conversation_history) > self.config.context_window + 1:
            # 保留 system + 最近的 context_window 条消息
            self.conversation_history = [self.conversation_history[0]] + \
                self.conversation_history[-self.config.context_window:]
        
        try:
            if self.config.backend == AgentBackend.OPENAI:
                response = self._chat_openai(user_input)
            elif self.config.backend == AgentBackend.GOOGLE:
                response = self._chat_google(user_input)
            elif self.config.backend == AgentBackend.ALIYUN:
                response = self._chat_aliyun(user_input)
            elif self.config.backend == AgentBackend.LOCAL:
                response = self._chat_local(user_input)
            elif self.config.backend == AgentBackend.CUSTOM:
                response = self._chat_custom(user_input)
            elif self.config.backend == AgentBackend.MOCK:
                response = self._chat_mock(user_input)
            else:
                return AgentResponse(
                    text="", 
                    success=False, 
                    error=f"不支持的后端：{self.config.backend}"
                )
            
            # 添加助手响应到历史
            if response.success:
                self.conversation_history.append(
                    Message(role="assistant", content=response.text)
                )
            
            return response
            
        except Exception as e:
            return AgentResponse(
                text="", 
                success=False, 
                error=str(e)
            )
    
    def _chat_openai(self, user_input: str) -> AgentResponse:
        """OpenAI API 调用"""
        try:
            from openai import OpenAI
            
            api_key = self.config.api_key or os.getenv("OPENAI_API_KEY")
            if not api_key:
                return AgentResponse("", False, "OpenAI API Key 未配置")
            
            client = OpenAI(api_key=api_key)
            
            messages = [
                {"role": m.role, "content": m.content} 
                for m in self.conversation_history
            ]
            
            response = client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature
            )
            
            text = response.choices[0].message.content.strip()
            return AgentResponse(
                text=text, 
                success=True,
                metadata={"usage": response.usage.model_dump() if response.usage else {}}
            )
            
        except ImportError:
            return AgentResponse("", False, "OpenAI 库未安装：pip install openai")
        except Exception as e:
            return AgentResponse("", False, f"OpenAI 请求失败：{e}")
    
    def _chat_google(self, user_input: str) -> AgentResponse:
        """Google Gemini API 调用"""
        try:
            import requests
            
            api_key = self.config.google_api_key or self.config.api_key or os.getenv("GOOGLE_API_KEY")
            if not api_key:
                return AgentResponse("", False, "Google API Key 未配置")
            
            # 默认模型
            model = self.config.model or "gemini-2.0-flash-exp"
            
            # 转换消息格式 (Gemini 使用 contents 格式)
            contents = []
            for msg in self.conversation_history:
                if msg.role == "system":
                    # Gemini 不支持 system role，放在第一条 user 消息中
                    continue
                elif msg.role == "user":
                    contents.append({"role": "user", "parts": [{"text": msg.content}]})
                elif msg.role == "assistant":
                    contents.append({"role": "model", "parts": [{"text": msg.content}]})
            
            # 如果有 system prompt，添加到第一条 user 消息
            system_msg = self.conversation_history[0].content if self.conversation_history[0].role == "system" else ""
            if system_msg and contents:
                contents[0]["parts"][0]["text"] = f"{system_msg}\n\n{contents[0]['parts'][0]['text']}"
            
            headers = {
                "Content-Type": "application/json"
            }
            
            payload = {
                "contents": contents,
                "generationConfig": {
                    "maxOutputTokens": self.config.max_tokens,
                    "temperature": self.config.temperature
                }
            }
            
            # 使用 REST API
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            
            response = requests.post(url, headers=headers, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            # 提取文本
            if "candidates" in result and len(result["candidates"]) > 0:
                text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
            else:
                text = ""
            
            return AgentResponse(
                text=text, 
                success=True,
                metadata={"usage": result.get("usageMetadata", {})}
            )
            
        except Exception as e:
            return AgentResponse("", False, f"Google 请求失败：{e}")
    
    def _chat_aliyun(self, user_input: str) -> AgentResponse:
        """阿里云通义千问 API 调用"""
        try:
            import requests
            
            api_key = self.config.aliyun_dashscope_api_key or os.getenv("DASHSCOPE_API_KEY")
            if not api_key:
                return AgentResponse("", False, "阿里云 DashScope API Key 未配置")
            
            model = self.config.model or "qwen-turbo"
            
            messages = [
                {"role": m.role, "content": m.content} 
                for m in self.conversation_history
            ]
            
            headers = {
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": model,
                "messages": messages,
                "max_tokens": self.config.max_tokens,
                "temperature": self.config.temperature
            }
            
            response = requests.post(
                "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            text = result["choices"][0]["message"]["content"].strip()
            
            return AgentResponse(
                text=text, 
                success=True,
                metadata={"usage": result.get("usage", {})}
            )
            
        except Exception as e:
            return AgentResponse("", False, f"阿里云请求失败：{e}")
    
    def _chat_local(self, user_input: str) -> AgentResponse:
        """本地模型调用 (Ollama 等)"""
        try:
            import requests
            
            api_url = self.config.api_url or "http://localhost:11434/api/generate"
            
            payload = {
                "model": self.config.model,
                "prompt": user_input,
                "stream": False
            }
            
            response = requests.post(api_url, json=payload, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            text = result.get("response", "").strip()
            
            return AgentResponse(text=text, success=True)
            
        except Exception as e:
            return AgentResponse("", False, f"本地模型请求失败：{e}")
    
    def _chat_custom(self, user_input: str) -> AgentResponse:
        """自定义 API 调用"""
        try:
            import requests
            
            if not self.config.api_url:
                return AgentResponse("", False, "自定义 API URL 未配置")
            
            payload = {
                "message": user_input,
                "history": [
                    {"role": m.role, "content": m.content} 
                    for m in self.conversation_history[:-1]
                ]
            }
            
            headers = {}
            if self.config.api_key:
                headers["Authorization"] = f"Bearer {self.config.api_key}"
            
            response = requests.post(
                self.config.api_url, 
                json=payload, 
                headers=headers,
                timeout=30
            )
            response.raise_for_status()
            
            result = response.json()
            text = result.get("response", result.get("text", "")).strip()
            
            return AgentResponse(text=text, success=True)
            
        except Exception as e:
            return AgentResponse("", False, f"自定义 API 请求失败：{e}")
    
    def _chat_mock(self, user_input: str) -> AgentResponse:
        """模拟响应 (测试用)"""
        import random
        
        mock_responses = [
            "我听到了，正在处理...",
            "这是一个很好的问题！",
            "让我想想... 嗯，我觉得可以这样做。",
            "明白了，我会帮您处理。",
            f"您说的是：{user_input}，对吗？"
        ]
        
        return AgentResponse(
            text=random.choice(mock_responses), 
            success=True,
            metadata={"mock": True}
        )
    
    def clear_history(self):
        """清空对话历史"""
        self.conversation_history = [
            Message(role="system", content=self.config.system_prompt)
        ]
    
    def get_history(self) -> List[Dict[str, str]]:
        """获取对话历史"""
        return [{"role": m.role, "content": m.content} for m in self.conversation_history]


# 便捷函数
def quick_chat(message: str, backend: AgentBackend = AgentBackend.MOCK) -> str:
    """快速对话"""
    config = AgentConfig(backend=backend)
    agent = Agent(config)
    response = agent.chat(message)
    return response.text if response.success else f"错误：{response.error}"


if __name__ == "__main__":
    # 测试 Agent
    agent = Agent(AgentConfig(backend=AgentBackend.MOCK))
    print("Agent 测试 (模拟模式)")
    
    while True:
        user_input = input("\n您：").strip()
        if user_input.lower() in ["quit", "exit", "q"]:
            break
        
        response = agent.chat(user_input)
        if response.success:
            print(f"助手：{response.text}")
        else:
            print(f"错误：{response.error}")
