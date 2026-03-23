"""
配置管理测试模块

测试 AgentConfig 类的功能:
1. 从环境变量加载配置
2. 验证 API Key 格式
3. 验证模型名称
4. 验证参数范围(temperature, max_tokens 等)

作者: AI Agent Learning Project
日期: 2026-03-23
"""

import pytest
import os
from pydantic import ValidationError


# 使用 pytest fixture 设置测试环境变量
@pytest.fixture
def valid_env_vars(monkeypatch):
    """
    设置有效的环境变量用于测试
    
    monkeypatch 是 pytest 提供的工具,用于临时修改环境变量
    测试结束后会自动恢复原始值
    """
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test1234567890abcdefghijklmnopqrst")
    monkeypatch.setenv("OPENAI_MODEL", "gpt-3.5-turbo")
    monkeypatch.setenv("OPENAI_TEMPERATURE", "0.7")
    monkeypatch.setenv("MAX_CONTEXT_TURNS", "10")


@pytest.fixture
def invalid_api_key_env(monkeypatch):
    """设置无效的 API Key"""
    monkeypatch.setenv("OPENAI_API_KEY", "invalid-key-without-sk-prefix")


class TestAgentConfig:
    """AgentConfig 配置类测试套件"""
    
    def test_load_config_from_env(self, valid_env_vars):
        """
        测试从环境变量加载配置
        
        验证点:
        - 能成功创建 AgentConfig 实例
        - 配置值与环境变量一致
        """
        from src.core.config import AgentConfig
        
        config = AgentConfig()
        
        assert config.openai_api_key == "sk-test1234567890abcdefghijklmnopqrst"
        assert config.openai_model == "gpt-3.5-turbo"
        assert config.openai_temperature == 0.7
        assert config.max_context_turns == 10
    
    def test_api_key_validation_invalid_format(self, invalid_api_key_env):
        """
        测试 API Key 格式验证 - 无效格式
        
        验证点:
        - 不以 'sk-' 开头的 Key 应该抛出 ValidationError
        """
        from src.core.config import AgentConfig
        
        with pytest.raises(ValidationError) as exc_info:
            config = AgentConfig()
        
        # 验证错误消息包含 'sk-' 相关提示
        assert "sk-" in str(exc_info.value).lower()
    
    def test_api_key_validation_empty(self, monkeypatch):
        """
        测试 API Key 验证 - 空值
        
        验证点:
        - 空的 API Key 应该抛出 ValidationError
        """
        from src.core.config import AgentConfig
        
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        
        with pytest.raises(ValidationError):
            config = AgentConfig()
    
    def test_model_validation_invalid_model(self, valid_env_vars, monkeypatch):
        """
        测试模型名称验证 - 不支持的模型
        
        验证点:
        - 不在允许列表中的模型应该抛出 ValidationError
        """
        from src.core.config import AgentConfig
        
        monkeypatch.setenv("OPENAI_MODEL", "gpt-unknown-model")
        
        with pytest.raises(ValidationError) as exc_info:
            config = AgentConfig()
        
        assert "不支持的模型" in str(exc_info.value) or "model" in str(exc_info.value).lower()
    
    def test_temperature_range_validation(self, valid_env_vars, monkeypatch):
        """
        测试 temperature 参数范围验证
        
        验证点:
        - temperature 必须在 [0, 2] 范围内
        - 超出范围应该抛出 ValidationError
        """
        from src.core.config import AgentConfig
        
        # 测试超出上限
        monkeypatch.setenv("OPENAI_TEMPERATURE", "3.0")
        with pytest.raises(ValidationError):
            config = AgentConfig()
        
        # 测试低于下限
        monkeypatch.setenv("OPENAI_TEMPERATURE", "-0.1")
        with pytest.raises(ValidationError):
            config = AgentConfig()
    
    def test_max_tokens_validation(self, valid_env_vars, monkeypatch):
        """
        测试 max_tokens 参数验证
        
        验证点:
        - max_tokens 必须大于 0
        """
        from src.core.config import AgentConfig
        
        monkeypatch.setenv("OPENAI_MAX_TOKENS", "0")
        with pytest.raises(ValidationError):
            config = AgentConfig()
    
    def test_default_values(self, monkeypatch):
        """
        测试默认配置值
        
        验证点:
        - 只提供必需参数时,其他参数使用默认值
        """
        from src.core.config import AgentConfig
        
        # 只设置必需的 API Key
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test1234567890")
        
        config = AgentConfig()
        
        # 验证默认值
        assert config.openai_model == "gpt-3.5-turbo"
        assert config.openai_temperature == 0.7
        assert config.openai_max_tokens == 2000
        assert config.max_context_turns == 10
        assert config.log_level == "INFO"
    
    def test_config_immutability(self, valid_env_vars):
        """
        测试配置不可变性(可选)
        
        验证点:
        - Pydantic 模型默认是可变的,但可以设置为不可变
        """
        from src.core.config import AgentConfig
        
        config = AgentConfig()
        original_model = config.openai_model
        
        # 如果配置了 frozen=True,下面这行会抛出异常
        # 目前配置是可变的,所以这个测试只是记录当前行为
        config.openai_model = "gpt-4"
        assert config.openai_model == "gpt-4"
