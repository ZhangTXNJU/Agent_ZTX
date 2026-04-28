"""
测试 DeepSeek API 连接和 Function Calling 支持
"""
import os
from openai import OpenAI

# 从环境变量读取配置
api_key = "sk-ef3167ad803a42f98cdae7b3d03ba0d0"
base_url = "https://api.deepseek.com"
model = "deepseek-chat"

print(f"测试配置:")
print(f"  API Key: {api_key[:20]}...")
print(f"  Base URL: {base_url}")
print(f"  Model: {model}")
print()

# 创建客户端
client = OpenAI(api_key=api_key, base_url=base_url)

# 测试1: 简单对话
print("=== 测试1: 简单对话 ===")
try:
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": "你好"}
        ],
        max_tokens=100
    )
    print(f"成功: {response.choices[0].message.content}")
except Exception as e:
    print(f"失败: {type(e).__name__} - {e}")

print()

# 测试2: Function Calling
print("=== 测试2: Function Calling ===")
try:
    tools = [
        {
            "type": "function",
            "function": {
                "name": "get_weather",
                "description": "获取指定城市的天气信息",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "city": {
                            "type": "string",
                            "description": "城市名称，例如：北京"
                        }
                    },
                    "required": ["city"]
                }
            }
        }
    ]
    
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": "北京天气怎么样？"}
        ],
        tools=tools,
        tool_choice="auto"
    )
    
    message = response.choices[0].message
    if message.tool_calls:
        print(f"成功: LLM决定调用工具")
        for call in message.tool_calls:
            print(f"  - {call.function.name}: {call.function.arguments}")
    else:
        print(f"成功: LLM直接回复（未调用工具）")
        print(f"  内容: {message.content}")
        
except Exception as e:
    print(f"失败: {type(e).__name__}")
    print(f"详细信息: {e}")

print("\n测试完成！")
