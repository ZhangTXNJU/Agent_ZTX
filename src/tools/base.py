"""
工具基类和装饰器定义

本模块提供工具开发的基础设施:
- BaseTool: 工具的抽象基类
- 工具装饰器: 用于声明工具的元信息
"""

from abc import ABC, abstractmethod
from typing import Any, Callable, Dict, Optional


class BaseTool(ABC):
    """
    工具基类
    
    所有工具都应该继承这个类并实现execute方法
    提供统一的工具接口和元信息管理
    """
    
    def __init__(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any]
    ):
        """
        初始化工具
        
        Args:
            name: 工具名称(必须唯一,供LLM识别)
            description: 工具描述(告诉LLM这个工具的作用)
            parameters: 参数JSON Schema(定义工具接受的参数格式)
        """
        self.name = name
        self.description = description
        self.parameters = parameters
    
    @abstractmethod
    def execute(self, **kwargs) -> Any:
        """
        执行工具逻辑
        
        子类必须实现这个方法,定义工具的具体功能
        
        Args:
            **kwargs: 工具参数(从LLM的arguments解析而来)
        
        Returns:
            工具执行结果(任意类型,会被序列化为JSON)
        
        Raises:
            Exception: 执行失败时抛出异常
        """
        pass
    
    def to_openai_tool(self) -> Dict[str, Any]:
        """
        转换为OpenAI工具格式
        
        将工具元信息转换为OpenAI Function Calling API要求的格式
        
        Returns:
            符合OpenAI tools参数规范的字典
        """
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }
    
    def __repr__(self) -> str:
        return f"<Tool: {self.name}>"


class ToolMetadata:
    """
    工具元数据
    
    用于装饰器模式,存储函数式工具的元信息
    """
    
    def __init__(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any],
        func: Callable
    ):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.func = func
    
    def execute(self, **kwargs) -> Any:
        """执行被装饰的函数"""
        return self.func(**kwargs)
    
    def to_openai_tool(self) -> Dict[str, Any]:
        """转换为OpenAI工具格式"""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters
            }
        }
    
    def __repr__(self) -> str:
        return f"<ToolMetadata: {self.name}>"


def tool(
    name: str,
    description: str,
    parameters: Optional[Dict[str, Any]] = None
):
    """
    工具装饰器
    
    使用装饰器语法将普通函数转换为工具
    这是推荐的工具定义方式,比继承BaseTool更简洁
    
    使用示例:
        @tool(
            name="get_weather",
            description="获取指定城市的天气信息",
            parameters={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称"
                    }
                },
                "required": ["city"]
            }
        )
        def get_weather(city: str) -> dict:
            # 实现天气查询逻辑
            return {"city": city, "temperature": 25}
    
    Args:
        name: 工具名称
        description: 工具描述
        parameters: 参数JSON Schema(可选,默认为无参数工具)
    
    Returns:
        装饰器函数
    """
    if parameters is None:
        parameters = {
            "type": "object",
            "properties": {},
            "required": []
        }
    
    def decorator(func: Callable) -> ToolMetadata:
        """实际的装饰器函数"""
        return ToolMetadata(
            name=name,
            description=description,
            parameters=parameters,
            func=func
        )
    
    return decorator
