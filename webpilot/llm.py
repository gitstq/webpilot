"""LLM集成模块"""

import json
from abc import ABC, abstractmethod
from typing import Any, Optional

import httpx
from rich.console import Console

from .config import LLMConfig

console = Console()


class BaseLLM(ABC):
    """LLM基类"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
    
    @abstractmethod
    async def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """生成文本"""
        pass
    
    @abstractmethod
    async def chat(self, messages: list[dict[str, str]]) -> str:
        """对话模式"""
        pass


class OpenAILLM(BaseLLM):
    """OpenAI LLM"""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.api_key = config.api_key
        self.base_url = config.base_url or "https://api.openai.com/v1"
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        return await self.chat(messages)
    
    async def chat(self, messages: list[dict[str, str]]) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        payload = {
            "model": self.config.model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }
        
        try:
            response = await self.client.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]
        except httpx.HTTPError as e:
            console.print(f"[red]❌ API请求失败: {e}[/red]")
            raise
    
    async def close(self):
        await self.client.aclose()


class AnthropicLLM(BaseLLM):
    """Anthropic Claude LLM"""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.api_key = config.api_key
        self.base_url = config.base_url or "https://api.anthropic.com/v1"
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        messages = [{"role": "user", "content": prompt}]
        return await self.chat(messages, system_prompt)
    
    async def chat(self, messages: list[dict[str, str]], system_prompt: Optional[str] = None) -> str:
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json",
            "anthropic-version": "2023-06-01",
        }
        
        payload: dict[str, Any] = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": self.config.max_tokens,
            "temperature": self.config.temperature,
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            response = await self.client.post(
                f"{self.base_url}/messages",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data["content"][0]["text"]
        except httpx.HTTPError as e:
            console.print(f"[red]❌ API请求失败: {e}[/red]")
            raise
    
    async def close(self):
        await self.client.aclose()


class OllamaLLM(BaseLLM):
    """Ollama本地模型"""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.base_url = config.base_url or "http://localhost:11434"
        self.client = httpx.AsyncClient(timeout=120.0)
    
    async def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        payload: dict[str, Any] = {
            "model": self.config.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self.config.temperature,
            },
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data["response"]
        except httpx.HTTPError as e:
            console.print(f"[red]❌ Ollama请求失败: {e}[/red]")
            raise
    
    async def chat(self, messages: list[dict[str, str]]) -> str:
        payload = {
            "model": self.config.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.config.temperature,
            },
        }
        
        try:
            response = await self.client.post(
                f"{self.base_url}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
            return data["message"]["content"]
        except httpx.HTTPError as e:
            console.print(f"[red]❌ Ollama请求失败: {e}[/red]")
            raise
    
    async def close(self):
        await self.client.aclose()


def create_llm(config: LLMConfig) -> BaseLLM:
    """创建LLM实例"""
    if config.provider == "openai":
        return OpenAILLM(config)
    elif config.provider == "anthropic":
        return AnthropicLLM(config)
    elif config.provider == "ollama":
        return OllamaLLM(config)
    else:
        raise ValueError(f"不支持的LLM提供商: {config.provider}")
