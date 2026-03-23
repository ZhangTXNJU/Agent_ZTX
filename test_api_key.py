"""
DeepSeek API Key 测试工具

用于验证 API Key 是否有效
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

# 加载 .env 文件
load_dotenv()

# 读取配置
api_key = os.getenv("OPENAI_API_KEY")
base_url = os.getenv("OPENAI_BASE_URL")
model = os.getenv("OPENAI_MODEL")

print("=" * 60)
print("DeepSeek API Key 验证工具")
print("=" * 60)

# 检查配置
print(f"\n📝 配置检查:")
print(f"  API Key: {api_key[:10]}...{api_key[-10:] if api_key else 'None'} (长度: {len(api_key) if api_key else 0})")
print(f"  Base URL: {base_url}")
print(f"  Model: {model}")

# 验证 API Key 格式
if not api_key:
    print("\n❌ 错误: OPENAI_API_KEY 未设置")
    print("请检查 .env 文件是否存在且包含 OPENAI_API_KEY")
    exit(1)

if not api_key.startswith("sk-"):
    print(f"\n⚠️  警告: API Key 不是以 'sk-' 开头")
    print(f"当前值: {api_key[:20]}...")
    print("请确认是否复制正确")

if len(api_key) < 20:
    print(f"\n⚠️  警告: API Key 长度过短 ({len(api_key)} 字符)")
    print("DeepSeek API Key 通常有 40+ 字符")
    print("请确认是否完整复制")

# 测试 API 连接
print(f"\n🔌 测试 API 连接...")

try:
    client = OpenAI(api_key=api_key, base_url=base_url)
    
    print("   发送测试请求...")
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": "Hi"}
        ],
        max_tokens=10
    )
    
    reply = response.choices[0].message.content
    
    print(f"\n✅ 成功!")
    print(f"   模型回复: {reply}")
    print(f"   Token 使用: {response.usage.total_tokens}")
    print(f"\n🎉 你的 API Key 配置正确,可以正常使用!")
    
except Exception as e:
    print(f"\n❌ 失败!")
    print(f"   错误信息: {e}")
    
    if "401" in str(e) or "authentication" in str(e).lower():
        print(f"\n💡 解决方案:")
        print(f"   1. 访问 https://platform.deepseek.com/api_keys")
        print(f"   2. 检查 API Key 是否存在且有效")
        print(f"   3. 确认账户有余额(充值至少 1 元)")
        print(f"   4. 重新创建 API Key 并完整复制到 .env 文件")
    elif "connection" in str(e).lower():
        print(f"\n💡 解决方案:")
        print(f"   1. 检查网络连接")
        print(f"   2. 确认可以访问 {base_url}")
    else:
        print(f"\n💡 建议:")
        print(f"   查看完整错误信息,联系技术支持")

print("\n" + "=" * 60)
