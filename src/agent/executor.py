"""
Agent执行引擎

本模块实现基于ReAct模式的Agent执行循环:
- 支持多轮工具调用
- LLM推理 → 工具执行 → 结果反馈 → 继续推理
- 防止死循环的安全机制
"""

from typing import List, Dict, Any, Optional
from loguru import logger

from src.agent.models import ToolCall, ToolResult
from src.llm.client import LLMClient
from src.tools.registry import ToolRegistry


class AgentExecutor:
    """
    Agent执行引擎
    
    实现ReAct (Reason + Act) 执行循环:
    1. Think: LLM分析用户需求
    2. Act: LLM决定调用工具或直接回复
    3. Observe: 获取工具执行结果
    4. Think: LLM基于结果继续推理
    5. 重复2-4,直到LLM给出最终答案
    
    使用示例:
        executor = AgentExecutor(llm_client, tool_registry)
        response = executor.run("北京天气怎么样?", conversation_messages)
    """
    
    def __init__(
        self,
        llm_client: LLMClient,
        tool_registry: ToolRegistry,
        max_iterations: int = 10,
        system_prompt: Optional[str] = None
    ):
        """
        初始化执行引擎
        
        Args:
            llm_client: LLM客户端实例
            tool_registry: 工具注册中心实例
            max_iterations: 最大迭代次数(防止死循环)
            system_prompt: 系统提示词(可选)
        """
        self.llm = llm_client
        self.tools = tool_registry
        self.max_iterations = max_iterations
        
        # 默认系统提示词
        self.system_prompt = system_prompt or self._default_system_prompt()
        
        logger.info(
            f"Agent执行引擎初始化: "
            f"max_iterations={max_iterations}, "
            f"tools={len(self.tools)}"
        )
    
    def _default_system_prompt(self) -> str:
        """
        默认系统提示词
        
        指导LLM如何使用工具和生成回复
        """
        return """你是一个智能助手,可以使用工具来帮助用户解决问题。

当用户询问需要外部信息时(如天气、时间、搜索等),你应该:
1. 分析用户需求,判断需要使用哪个工具
2. 调用相应的工具获取信息
3. 基于工具返回的结果,用自然语言向用户解释

注意事项:
- 用通俗易懂的语言回复,避免直接输出技术格式的数据
- 如果工具执行失败,向用户说明原因并提供建议
- 可以根据需要多次调用工具,直到获得完整信息
- 始终保持礼貌和专业
"""
    
    def run(
        self,
        user_input: str,
        messages: List[Dict[str, Any]],
        verbose: bool = False
    ) -> str:
        """
        执行Agent循环
        
        Args:
            user_input: 用户输入
            messages: 历史对话消息列表
            verbose: 是否输出详细执行日志
        
        Returns:
            LLM的最终回复(自然语言)
        
        Raises:
            Exception: 执行过程中的各种异常
        """
        # 确保有system prompt
        if not messages or messages[0].get("role") != "system":
            messages.insert(0, {
                "role": "system",
                "content": self.system_prompt
            })
        
        # 添加用户输入
        messages.append({
            "role": "user",
            "content": user_input
        })
        
        logger.info(f"开始执行Agent循环: input='{user_input}'")
        
        # 获取工具列表
        tools = self.tools.get_openai_tools()
        
        # ReAct循环
        for iteration in range(self.max_iterations):
            if verbose:
                logger.debug(f"===== 迭代 {iteration + 1}/{self.max_iterations} =====")
            
            # Step 1: LLM推理
            try:
                response = self.llm.chat_with_tools(
                    messages=messages,
                    tools=tools,
                    tool_choice="auto"
                )
            except Exception as e:
                # 详细记录异常信息，但避免中文输出到控制台
                error_type = type(e).__name__
                error_msg = str(e)
                
                # 只在日志文件中记录详细信息（文件是UTF-8编码）
                logger.error(f"LLM API调用失败 - 类型: {error_type}")
                logger.error(f"错误详情: {error_msg}")
                
                # 返回安全的ASCII错误消息
                return f"AI服务调用失败，请检查网络连接和API配置。错误类型: {error_type}"
            
            # Step 2: 检查是否需要调用工具
            tool_calls_data = response.get("tool_calls")
            
            if not tool_calls_data:
                # 没有工具调用,LLM给出了最终答案
                final_answer = response.get("content", "")
                
                if verbose:
                    logger.success(f"获得最终答案 (迭代{iteration + 1}次)")
                
                # 将assistant的回复加入消息历史
                messages.append({
                    "role": "assistant",
                    "content": final_answer
                })
                
                logger.info(f"Agent执行完成: iterations={iteration + 1}")
                return final_answer
            
            # Step 3: 有工具调用,执行工具
            if verbose:
                logger.info(f"检测到 {len(tool_calls_data)} 个工具调用")
            
            # 将assistant的tool_calls消息加入历史
            messages.append({
                "role": "assistant",
                "content": response.get("content"),
                "tool_calls": tool_calls_data
            })
            
            # 执行每个工具调用
            for call_data in tool_calls_data:
                tool_call = ToolCall(**call_data)
                
                if verbose:
                    logger.info(
                        f"执行工具: {tool_call.name}({tool_call.arguments})"
                    )
                
                # 执行工具
                execution_result = self.tools.execute(
                    tool_name=tool_call.name,
                    arguments=tool_call.arguments
                )
                
                # 创建工具结果
                tool_result = ToolResult(
                    tool_call_id=tool_call.id,
                    tool_name=tool_call.name,
                    success=execution_result["success"],
                    result=execution_result["result"],
                    error=execution_result["error"],
                    execution_time=execution_result["execution_time"]
                )
                
                if verbose:
                    logger.info(f"工具执行结果: {tool_result}")
                
                # 将工具结果加入消息历史
                messages.append(tool_result.to_message())
            
            # Step 4: 继续循环,LLM会基于工具结果进行下一轮推理
        
        # 达到最大迭代次数
        logger.warning(f"达到最大迭代次数({self.max_iterations}),强制结束")
        
        # 尝试让LLM基于当前信息给出回复
        try:
            messages.append({
                "role": "user",
                "content": "请基于已有信息给出回复,不要再调用工具。"
            })
            
            response = self.llm.chat_with_tools(
                messages=messages,
                tools=tools,
                tool_choice="none"  # 强制不调用工具
            )
            
            return response.get("content", "任务执行超时,请简化你的请求。")
        
        except Exception as e:
            logger.error(f"强制结束时LLM调用失败: {e}")
            return "任务执行超时,请简化你的请求。"
    
    def update_system_prompt(self, new_prompt: str) -> None:
        """
        更新系统提示词
        
        Args:
            new_prompt: 新的系统提示词
        """
        self.system_prompt = new_prompt
        logger.info("系统提示词已更新")
