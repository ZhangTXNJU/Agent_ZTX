# Research: Function Calling技术调研

**Feature**: AI天气查询助手(Function Calling)  
**Date**: 2026-03-24  
**Purpose**: 调研Function Calling API实现方案,天气数据获取方式,以及工具系统架构设计

---

## 1. Function Calling API研究

### 1.1 OpenAI Function Calling机制

**核心原理**:
- LLM在推理时可以"决定"调用外部函数
- 开发者定义工具的JSON Schema(函数名、参数、描述)
- LLM根据用户输入生成函数调用请求
- 开发者执行函数并将结果返回给LLM
- LLM整合结果生成最终回复

**API调用示例**:
```python
response = client.chat.completions.create(
    model="gpt-4",
    messages=[{"role": "user", "content": "北京天气怎么样?"}],
    tools=[{
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "城市名称"
                    }
                },
                "required": ["city"]
            }
        }
    }],
    tool_choice="auto"  # auto | required | none | {"type": "function", "function": {"name": "..."}}
)
```

**返回格式**:
```json
{
  "choices": [{
    "message": {
      "role": "assistant",
      "content": null,
      "tool_calls": [{
        "id": "call_abc123",
        "type": "function",
        "function": {
          "name": "get_weather",
          "arguments": "{\"city\":\"北京\"}"
        }
      }]
    }
  }]
}
```

### 1.2 DeepSeek兼容性验证

**决策**: ✅ **DeepSeek支持OpenAI兼容的Function Calling**

**依据**:
- DeepSeek API文档明确支持`tools`参数
- 使用`openai` Python SDK,设置`base_url`即可无缝切换
- 参数格式完全一致,无需额外适配

**配置示例**:
```python
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url="https://api.deepseek.com"  # DeepSeek端点
)
```

---

## 2. 天气数据获取方案

### 2.1 方案对比

| 方案 | 优点 | 缺点 | 适用场景 |
|------|------|------|----------|
| **中国气象局网页抓取** | 官方权威数据,免费 | 网页结构可能变化,解析复杂 | 学习项目,短期使用 |
| **和风天气API** | 稳定API,文档完善 | 免费额度有限(1000次/天) | 生产环境 |
| **心知天气API** | 中国本土化好 | 需要注册账号 | 商业项目 |
| **OpenWeatherMap** | 国际标准,社区大 | 中国城市覆盖不全 | 国际化项目 |

### 2.2 最终决策

**选择**: **中国气象局网页抓取 + 和风天气API备用**

**理由**:
1. **学习目标**: 实践网页解析技术(BeautifulSoup)
2. **零成本**: 无需API Key,适合学习项目
3. **权威数据**: 官方来源,数据准确
4. **可扩展**: 架构支持未来切换到API

**实现方式**:
```python
# 中国气象局URL模式
url = f"http://www.weather.com.cn/weather/{city_code}.shtml"

# 使用requests获取网页
response = requests.get(url, headers={"User-Agent": "..."})

# 使用BeautifulSoup解析
soup = BeautifulSoup(response.text, 'html.parser')
temperature = soup.select_one('.tem').text
weather = soup.select_one('.wea').text
```

### 2.3 城市编码映射

中国气象局使用城市编码(非通用编码),需要建立映射表:

```python
CITY_CODES = {
    "北京": "101010100",
    "上海": "101020100",
    "广州": "101280101",
    "深圳": "101280601",
    # ... 50+ 主要城市
}
```

**获取方式**:
- 从中国气象局官网手动收集
- 或使用第三方维护的映射表(GitHub开源资源)

---

## 3. 工具注册系统设计

### 3.1 设计目标

- **易用性**: 使用装饰器语法,一行代码注册工具
- **类型安全**: 利用Pydantic验证参数类型
- **自动生成**: 从函数签名自动生成JSON Schema
- **可扩展**: 支持未来添加更多工具(搜索、文件、计算等)

### 3.2 注册系统架构

```python
# 核心类
class ToolRegistry:
    """工具注册中心"""
    _instance = None  # 单例模式
    
    def __init__(self):
        self.tools = {}  # {tool_name: {func, schema, description}}
    
    def register(self, name, description, parameters):
        """注册装饰器"""
        def decorator(func):
            self.tools[name] = {
                "function": func,
                "description": description,
                "parameters": parameters
            }
            return func
        return decorator
    
    def execute(self, name, arguments):
        """执行工具"""
        return self.tools[name]["function"](**arguments)
    
    def get_openai_tools(self):
        """转换为OpenAI格式"""
        return [{
            "type": "function",
            "function": {
                "name": name,
                "description": tool["description"],
                "parameters": tool["parameters"]
            }
        } for name, tool in self.tools.items()]
```

**使用示例**:
```python
tool_registry = ToolRegistry()

@tool_registry.register(
    name="get_weather",
    description="获取指定城市的天气",
    parameters={
        "type": "object",
        "properties": {
            "city": {"type": "string", "description": "城市名"}
        },
        "required": ["city"]
    }
)
def get_weather(city: str) -> dict:
    """获取天气信息"""
    # 实现逻辑
    return {"city": city, "temperature": 25, "weather": "晴"}
```

### 3.3 与Pydantic集成(可选优化)

未来可以利用Pydantic自动生成JSON Schema:

```python
from pydantic import BaseModel, Field

class WeatherQuery(BaseModel):
    city: str = Field(description="城市名称")
    days: int = Field(default=1, description="查询天数")

# 自动生成
parameters = WeatherQuery.model_json_schema()
```

---

## 4. Agent执行循环设计

### 4.1 ReAct模式

**Reason + Act**: AI交替进行推理和行动

```
循环流程:
1. Think: AI分析用户需求
2. Act: AI决定调用工具或回复
3. Observe: 获取工具执行结果
4. Think: AI基于结果继续推理
5. 重复2-4,直到AI给出最终答案
```

### 4.2 执行器架构

```python
class AgentExecutor:
    def __init__(self, llm_client, tool_registry, max_iterations=10):
        self.llm = llm_client
        self.tools = tool_registry
        self.max_iterations = max_iterations
    
    def run(self, user_input, messages):
        """执行Agent循环"""
        messages.append({"role": "user", "content": user_input})
        
        for i in range(self.max_iterations):
            # 调用LLM
            response = self.llm.chat_with_tools(
                messages, 
                tools=self.tools.get_openai_tools()
            )
            
            # 检查是否调用工具
            if response.tool_calls:
                # 执行工具
                for tool_call in response.tool_calls:
                    result = self.tools.execute(
                        tool_call.name,
                        json.loads(tool_call.arguments)
                    )
                    
                    # 返回结果给LLM
                    messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": json.dumps(result)
                    })
            else:
                # 最终答案
                return response.content
        
        return "任务超时,请简化你的请求"
```

### 4.3 错误处理策略

```python
try:
    result = tool.execute()
except NetworkError:
    # 网络错误 → 返回友好提示
    result = {"error": "网络连接失败,请检查网络"}
except ParseError:
    # 解析错误 → 记录日志并降级
    logger.error(f"解析失败: {raw_data}")
    result = {"error": "数据格式异常"}
except Exception as e:
    # 未知错误 → 记录详细日志
    logger.exception("工具执行失败")
    result = {"error": f"执行失败: {str(e)}"}
```

---

## 5. 浏览器打开机制

### 5.1 Python标准库方案

使用`webbrowser`模块(无需额外依赖):

```python
import webbrowser

def open_browser(url: str) -> dict:
    """在浏览器中打开URL"""
    try:
        webbrowser.open(url)
        return {"success": True, "url": url}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

**跨平台支持**:
- Windows: 调用默认浏览器
- Linux: 检测 firefox/chrome/chromium
- Mac: 调用 Safari 或默认浏览器

### 5.2 增强功能(可选)

```python
# 指定浏览器
webbrowser.get("chrome").open(url)

# 新标签页打开
webbrowser.open_new_tab(url)

# 新窗口打开
webbrowser.open_new(url)
```

---

## 6. 性能和缓存策略

### 6.1 天气数据缓存

**目标**: 减少重复API调用,提升响应速度

```python
from datetime import datetime, timedelta

class WeatherCache:
    def __init__(self, ttl_minutes=15):
        self.cache = {}  # {city: (data, expire_time)}
        self.ttl = timedelta(minutes=ttl_minutes)
    
    def get(self, city):
        if city in self.cache:
            data, expire = self.cache[city]
            if datetime.now() < expire:
                return data
        return None
    
    def set(self, city, data):
        expire = datetime.now() + self.ttl
        self.cache[city] = (data, expire)
```

### 6.2 超时控制

```python
import signal

def timeout_handler(signum, frame):
    raise TimeoutError("工具执行超时")

# 设置10秒超时
signal.signal(signal.SIGALRM, timeout_handler)
signal.alarm(10)

try:
    result = tool.execute()
finally:
    signal.alarm(0)  # 取消超时
```

---

## 7. 测试策略

### 7.1 单元测试

```python
def test_tool_registration():
    """测试工具注册"""
    registry = ToolRegistry()
    
    @registry.register("test_tool", "测试工具", {...})
    def test_func():
        return "success"
    
    assert "test_tool" in registry.tools
    assert registry.execute("test_tool", {}) == "success"

def test_weather_parsing():
    """测试天气数据解析"""
    html = """<div class="tem">25°C</div>"""
    result = parse_weather_html(html)
    assert result["temperature"] == 25
```

### 7.2 Mock测试

```python
@pytest.fixture
def mock_llm_response():
    """Mock LLM返回Function Calling"""
    return {
        "choices": [{
            "message": {
                "tool_calls": [{
                    "function": {
                        "name": "get_weather",
                        "arguments": '{"city":"北京"}'
                    }
                }]
            }
        }]
    }

def test_agent_executor(mock_llm_response, mocker):
    """测试Agent执行器"""
    mocker.patch.object(LLMClient, 'chat_with_tools', return_value=mock_llm_response)
    
    executor = AgentExecutor(llm, tools)
    result = executor.run("北京天气怎么样?", [])
    
    assert "北京" in result
```

---

## 8. 关键决策总结

| 决策点 | 选择 | 理由 |
|--------|------|------|
| **Function Calling API** | OpenAI格式(DeepSeek兼容) | 行业标准,无需额外适配 |
| **天气数据源** | 中国气象局网页抓取 | 免费、权威、适合学习 |
| **工具注册** | 装饰器+单例模式 | 简洁易用,易于扩展 |
| **执行模式** | ReAct循环(最多10轮) | 支持多步推理,防止死循环 |
| **浏览器调用** | Python webbrowser模块 | 标准库,跨平台支持 |
| **缓存策略** | 内存缓存(15分钟TTL) | 减少API调用,提升性能 |
| **测试方法** | pytest + mock | TDD标准,模拟外部依赖 |

---

## 9. 风险和缓解措施

| 风险 | 影响 | 缓解措施 |
|------|------|----------|
| 网页结构变化 | 解析失败 | 1. 添加多个备用选择器<br>2. 准备API备用方案 |
| API限流 | 查询失败 | 1. 缓存机制<br>2. 错误提示用户稍后重试 |
| 城市识别错误 | 查询错误城市 | 1. 城市名称规范化<br>2. 歧义时返回多个选项 |
| 执行循环卡死 | 性能问题 | 1. 最大迭代次数限制<br>2. 每轮超时控制 |
| DeepSeek不支持 | 功能无法使用 | 1. 提前测试验证<br>2. 文档说明API要求 |

---

## 10. 参考资料

- [OpenAI Function Calling文档](https://platform.openai.com/docs/guides/function-calling)
- [DeepSeek API文档](https://api-docs.deepseek.com/)
- [中国气象局官网](http://www.weather.com.cn/)
- [BeautifulSoup文档](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Python webbrowser模块](https://docs.python.org/3/library/webbrowser.html)
- [ReAct论文](https://arxiv.org/abs/2210.03629)

---

**研究完成日期**: 2026-03-24  
**状态**: ✅ 所有技术方案已明确,可进入Phase 1设计阶段
