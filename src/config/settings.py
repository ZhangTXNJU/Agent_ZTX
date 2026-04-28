"""
应用配置管理

使用pydantic-settings从环境变量读取配置
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os
from pathlib import Path

# 获取项目根目录（settings.py在src/config/，向上两级是根目录）
PROJECT_ROOT = Path(__file__).parent.parent.parent
ENV_FILE = PROJECT_ROOT / ".env"


class Settings(BaseSettings):
    """
    应用配置
    
    从.env文件或环境变量读取配置项
    """
    # LLM配置
    OPENAI_API_KEY: str
    OPENAI_MODEL: str = "gpt-3.5-turbo"
    OPENAI_BASE_URL: Optional[str] = None
    
    # Web服务配置
    BACKEND_HOST: str = "0.0.0.0"
    BACKEND_PORT: int = 8000
    
    # 会话配置
    SESSION_TIMEOUT_HOURS: int = 24
    MAX_MESSAGES_PER_SESSION: int = 100
    
    # 速率限制
    RATE_LIMIT_PER_MINUTE: int = 10
    
    # WebSocket配置
    WEBSOCKET_HEARTBEAT_INTERVAL: int = 30
    
    model_config = {
        "env_file": str(ENV_FILE),  # 使用绝对路径
        "env_file_encoding": "utf-8",
        "extra": "allow"  # 允许额外的字段
    }


# 全局配置实例
settings = Settings()
