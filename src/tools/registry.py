"""
工具注册中心

本模块实现工具的注册、管理和执行:
- ToolRegistry: 单例模式的工具注册中心
- 提供工具注册、查询、执行的统一接口
"""

import json
import time
from typing import Any, Dict, List, Optional, Union

from loguru import logger

from .base import BaseTool, ToolMetadata


class ToolRegistry:
    """
    工具注册中心
    
    使用单例模式管理所有可用的工具
    提供工具注册、查询、执行的核心功能
    """
    
    _instance: Optional['ToolRegistry'] = None
    
    def __new__(cls):
        """单例模式: 确保全局只有一个注册中心实例"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        """初始化注册中心"""
        if self._initialized:
            return
        
        # 工具存储: {tool_name: tool_instance}
        self._tools: Dict[str, Union[BaseTool, ToolMetadata]] = {}
        self._initialized = True
        
        logger.info("工具注册中心已初始化")
    
    def register(
        self,
        tool: Union[BaseTool, ToolMetadata],
        override: bool = False
    ) -> None:
        """
        注册工具
        
        Args:
            tool: 工具实例(BaseTool或ToolMetadata)
            override: 是否允许覆盖已存在的工具(默认False)
        
        Raises:
            ValueError: 工具名称已存在且override=False时
        """
        if tool.name in self._tools and not override:
            raise ValueError(
                f"工具 '{tool.name}' 已存在。"
                f"如需覆盖,请设置 override=True"
            )
        
        self._tools[tool.name] = tool
        logger.info(f"工具已注册: {tool.name}")
    
    def register_decorator(
        self,
        name: str,
        description: str,
        parameters: Dict[str, Any]
    ):
        """
        装饰器式注册
        
        提供@tool_registry.register装饰器语法
        
        使用示例:
            @tool_registry.register(
                name="get_weather",
                description="获取天气",
                parameters={...}
            )
            def get_weather(city: str):
                return {...}
        
        Args:
            name: 工具名称
            description: 工具描述
            parameters: 参数Schema
        
        Returns:
            装饰器函数
        """
        def decorator(func):
            tool_meta = ToolMetadata(
                name=name,
                description=description,
                parameters=parameters,
                func=func
            )
            self.register(tool_meta)
            return func
        
        return decorator
    
    def get_tool(self, name: str) -> Optional[Union[BaseTool, ToolMetadata]]:
        """
        获取工具实例
        
        Args:
            name: 工具名称
        
        Returns:
            工具实例,如果不存在返回None
        """
        return self._tools.get(name)
    
    def list_tools(self) -> List[str]:
        """
        列出所有已注册的工具名称
        
        Returns:
            工具名称列表
        """
        return list(self._tools.keys())
    
    def get_openai_tools(self) -> List[Dict[str, Any]]:
        """
        获取OpenAI格式的工具列表
        
        将所有注册的工具转换为OpenAI Function Calling API要求的格式
        用于chat_with_tools方法的tools参数
        
        Returns:
            OpenAI工具定义列表
        """
        return [tool.to_openai_tool() for tool in self._tools.values()]
    
    def execute(
        self,
        tool_name: str,
        arguments: Union[str, Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        执行工具
        
        根据工具名称和参数执行对应的工具,并返回标准化的结果
        
        Args:
            tool_name: 工具名称
            arguments: 工具参数(JSON字符串或字典)
        
        Returns:
            执行结果字典,格式:
            {
                "success": bool,
                "result": Any,  # 成功时的结果
                "error": str,   # 失败时的错误信息
                "execution_time": float
            }
        """
        start_time = time.time()
        
        # 检查工具是否存在
        tool = self.get_tool(tool_name)
        if tool is None:
            error_msg = f"工具 '{tool_name}' 不存在"
            logger.error(error_msg)
            return {
                "success": False,
                "result": None,
                "error": error_msg,
                "execution_time": time.time() - start_time
            }
        
        # 解析参数
        try:
            if isinstance(arguments, str):
                args = json.loads(arguments)
            else:
                args = arguments
        except json.JSONDecodeError as e:
            error_msg = f"参数解析失败: {str(e)}"
            logger.error(f"{error_msg}, arguments={arguments}")
            return {
                "success": False,
                "result": None,
                "error": error_msg,
                "execution_time": time.time() - start_time
            }
        
        # 执行工具
        try:
            logger.info(f"执行工具: {tool_name}, 参数: {args}")
            result = tool.execute(**args)
            execution_time = time.time() - start_time
            
            logger.success(
                f"工具执行成功: {tool_name}, "
                f"耗时: {execution_time:.2f}s"
            )
            
            return {
                "success": True,
                "result": result,
                "error": None,
                "execution_time": execution_time
            }
        
        except Exception as e:
            execution_time = time.time() - start_time
            error_msg = f"工具执行失败: {str(e)}"
            
            logger.exception(
                f"{error_msg}, tool={tool_name}, args={args}"
            )
            
            return {
                "success": False,
                "result": None,
                "error": error_msg,
                "execution_time": execution_time
            }
    
    def unregister(self, name: str) -> bool:
        """
        注销工具
        
        Args:
            name: 工具名称
        
        Returns:
            是否成功注销(工具存在则返回True)
        """
        if name in self._tools:
            del self._tools[name]
            logger.info(f"工具已注销: {name}")
            return True
        return False
    
    def clear(self) -> None:
        """清空所有已注册的工具"""
        self._tools.clear()
        logger.warning("所有工具已清空")
    
    def __len__(self) -> int:
        """返回已注册的工具数量"""
        return len(self._tools)
    
    def __repr__(self) -> str:
        return f"<ToolRegistry: {len(self)} tools registered>"
