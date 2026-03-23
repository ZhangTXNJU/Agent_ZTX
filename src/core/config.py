"""
配置管理模块

使用 Pydantic Settings 管理应用配置,支持:
1. 从环境变量读取配置
2. 从 .env 文件读取配置
3. 自动类型验证和转换
4. 自定义验证规则

作者: AI Agent Learning Project
日期: 2026-03-23
"""

from typing import Literal
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AgentConfig(BaseSettings):
    """
    Agent 配置管理类
    
    配置加载优先级(从高到低):
    1. 环境变量(Environment Variables)
    2. .env 文件
    3. 默认值(Field default)
    
    使用示例:
        # 自动从环境变量和 .env 文件加载
        config = AgentConfig()
        
        # 访问配置
        api_key = config.openai_api_key
        model = config.openai_model
    """
    
    # ============================================
    # OpenAI API 配置
    # ============================================
    
    openai_api_key: str = Field(
        ...,  # ... 表示必需字段,必须提供值
        description="API Key,格式为 sk-开头的字符串(支持 OpenAI/DeepSeek/兼容服务)"
    )
    
    openai_base_url: str = Field(
        default="https://api.openai.com/v1",
        description="API 基础 URL,支持 OpenAI 兼容服务(如 DeepSeek, 硅基流动等)"
    )
    
    openai_model: str = Field(
        default="gpt-3.5-turbo",
        description="模型名称(支持各种兼容模型,如 deepseek-chat, qwen-max 等)"
    )
    
    openai_temperature: float = Field(
        default=0.7,
        ge=0.0,  # greater than or equal 大于等于 0
        le=2.0,  # less than or equal 小于等于 2
        description="温度参数,控制输出随机性,范围 [0, 2]. 越高越随机,越低越确定"
    )
    
    openai_max_tokens: int = Field(
        default=2000,
        gt=0,  # greater than 大于 0
        description="单次回复最大 Token 数量(约等于字数,中文 1 token ≈ 1.5 字)"
    )
    
    # ============================================
    # Agent 行为配置
    # ============================================
    
    max_context_turns: int = Field(
        default=10,
        gt=0,
        description="上下文窗口大小(对话轮数)"
    )
    
    system_prompt: str = Field(
        default="你是一个智能助手,帮助用户学习 AI Agent 开发知识。请用清晰易懂的语言回答问题。",
        description="System Prompt,定义 Agent 的角色和行为"
    )
    
    # ============================================
    # 存储配置
    # ============================================
    
    conversation_dir: str = Field(
        default="data/conversations",
        description="对话历史保存目录"
    )
    
    # ============================================
    # 日志配置
    # ============================================
    
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="日志级别"
    )
    
    log_dir: str = Field(
        default="logs",
        description="日志文件保存目录"
    )
    
    # ============================================
    # Pydantic Settings 配置
    # ============================================
    
    model_config = SettingsConfigDict(
        # 从 .env 文件读取配置
        env_file=".env",
        # 支持 UTF-8 编码(中文等)
        env_file_encoding="utf-8",
        # 环境变量名不区分大小写
        case_sensitive=False,
        # 允许额外字段(不在模型中定义的环境变量)
        extra="ignore"
    )
    
    # ============================================
    # 自定义验证器
    # ============================================
    
    @field_validator("openai_api_key")
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """
        验证 OpenAI API Key 格式
        
        规则:
        1. 不能为空
        2. 不能是占位符文本
        3. 必须以 'sk-' 开头(OpenAI 标准格式)
        
        参数:
            v: API Key 字符串
        
        返回:
            验证通过的 API Key
        
        抛出:
            ValueError: 格式不正确时
        """
        # 检查空值
        if not v or not v.strip():
            raise ValueError(
                "OpenAI API Key 不能为空。"
                "请在 .env 文件中设置 OPENAI_API_KEY"
            )
        
        # 检查占位符
        if v in ["your-openai-api-key-here", "your-api-key"]:
            raise ValueError(
                "请将 .env 文件中的 OPENAI_API_KEY 替换为真实的 API Key"
            )
        
        # 检查格式(OpenAI API Key 以 sk- 开头)
        if not v.startswith("sk-"):
            raise ValueError(
                f"OpenAI API Key 格式错误,应该以 'sk-' 开头。"
                f"当前值: {v[:10]}..."
            )
        
        return v
    
    @field_validator("openai_model")
    @classmethod
    def validate_model(cls, v: str) -> str:
        """
        验证模型名称
        
        规则:
        允许任意模型名称(支持 OpenAI, DeepSeek, 通义千问等兼容服务)
        
        参数:
            v: 模型名称
        
        返回:
            验证通过的模型名称
        
        常见模型示例:
            - OpenAI: gpt-3.5-turbo, gpt-4, gpt-4o
            - DeepSeek: deepseek-chat, deepseek-coder
            - 通义千问: qwen-max, qwen-turbo
            - 智谱 AI: glm-4, glm-3-turbo
        """
        # 检查空值
        if not v or not v.strip():
            raise ValueError("模型名称不能为空")
        
        # 允许任意模型名称,方便切换不同服务
        return v
    
    def get_openai_client_config(self) -> dict:
        """
        获取 OpenAI 客户端配置字典
        
        返回:
            包含 API 配置的字典,可直接传递给 OpenAI 客户端
        
        使用示例:
            config = AgentConfig()
            client_config = config.get_openai_client_config()
            client = OpenAI(**client_config)
        
        说明:
            base_url 支持切换不同的 API 服务:
            - OpenAI: https://api.openai.com/v1 (默认)
            - DeepSeek: https://api.deepseek.com
            - 硅基流动: https://api.siliconflow.cn/v1
            - 其他兼容服务...
        """
        config_dict = {
            "api_key": self.openai_api_key,
            "base_url": self.openai_base_url,  # 支持自定义 API 地址
            "timeout": 30.0,  # 请求超时时间(秒)
            "max_retries": 3   # 最大重试次数
        }
        
        return config_dict
    
    def __repr__(self) -> str:
        """
        自定义字符串表示,隐藏敏感信息
        
        返回:
            安全的配置描述字符串
        """
        # 隐藏 API Key,只显示前缀和长度
        masked_key = f"{self.openai_api_key[:7]}...({len(self.openai_api_key)} chars)"
        
        return (
            f"AgentConfig(\n"
            f"  api_key={masked_key},\n"
            f"  model={self.openai_model},\n"
            f"  temperature={self.openai_temperature},\n"
            f"  max_tokens={self.openai_max_tokens},\n"
            f"  context_turns={self.max_context_turns},\n"
            f"  log_level={self.log_level}\n"
            f")"
        )


# 使用示例(仅用于演示)
if __name__ == "__main__":
    """
    配置管理模块测试
    
    运行方式: python src/core/config.py
    """
    try:
        # 加载配置
        config = AgentConfig()
        
        print("✅ 配置加载成功!")
        print(config)
        
        # 获取 OpenAI 客户端配置
        client_config = config.get_openai_client_config()
        print(f"\nOpenAI 客户端配置: {client_config}")
        
    except Exception as e:
        print(f"❌ 配置加载失败: {e}")
