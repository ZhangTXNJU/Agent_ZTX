"""
OpenAI API 客户端封装

提供简单易用的接口调用 OpenAI API,包含:
1. 自动重试机制
2. 错误处理
3. 日志记录

作者: AI Agent Learning Project
日期: 2026-03-23
"""

import time
from typing import List, Dict
from openai import OpenAI, APIError, APIConnectionError as OpenAIConnectionError, RateLimitError as OpenAIRateLimitError, AuthenticationError as OpenAIAuthenticationError
from src.llm.exceptions import APIConnectionError, AuthenticationError, RateLimitError, ModelNotFoundError
from src.core.logger import get_logger

logger = get_logger()


class LLMClient:
    """
    OpenAI LLM 客户端
    
    使用示例:
        client = LLMClient(api_key="sk-xxx", model="gpt-3.5-turbo")
        messages = [{"role": "user", "content": "Hello"}]
        response = client.chat(messages)
    """
    
    def __init__(
        self,
        api_key: str,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.7,
        max_tokens: int = 2000,
        max_retries: int = 3,
        base_url: str = "https://api.openai.com/v1"
    ):
        """
        初始化 LLM 客户端
        
        参数:
            api_key: API Key (支持 OpenAI, DeepSeek 等兼容服务)
            model: 模型名称
            temperature: 温度参数(0-2,越高越随机)
            max_tokens: 最大 Token 数
            max_retries: 最大重试次数
            base_url: API 基础 URL (支持切换不同服务)
        """
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_retries = max_retries
        
        # 创建 OpenAI 兼容客户端
        # base_url 参数允许切换到 DeepSeek, 硅基流动等服务
        self.client = OpenAI(
            api_key=api_key,
            base_url=base_url
        )
        
        logger.info(f"LLM 客户端初始化成功: model={model}, base_url={base_url}")
    
    def chat(self, messages: List[Dict[str, str]]) -> str:
        """
        发送对话请求到 OpenAI API
        
        参数:
            messages: 消息列表,格式 [{"role": "user", "content": "..."}]
        
        返回:
            AI 助手的回复内容
        
        抛出:
            APIConnectionError: 连接失败
            AuthenticationError: 认证失败
            RateLimitError: 速率限制
        """
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"调用 OpenAI API (attempt {attempt + 1}/{self.max_retries})")
                
                # 调用 OpenAI API
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens
                )
                
                # 提取回复内容
                reply = response.choices[0].message.content
                
                logger.info(f"API 调用成功: tokens={response.usage.total_tokens}")
                return reply
                
            except OpenAIAuthenticationError as e:
                logger.error(f"API 认证失败: {e}")
                raise AuthenticationError() from e
                
            except OpenAIRateLimitError as e:
                logger.warning(f"速率限制,等待后重试...")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # 指数退避
                    continue
                raise RateLimitError() from e
                
            except OpenAIConnectionError as e:
                logger.warning(f"连接失败,重试中...")
                if attempt < self.max_retries - 1:
                    time.sleep(1)
                    continue
                raise APIConnectionError() from e
                
            except Exception as e:
                logger.error(f"未知错误: {e}")
                raise
        
        raise APIConnectionError("达到最大重试次数")
