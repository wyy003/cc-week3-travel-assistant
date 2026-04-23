# Week 3 - 智能旅行助手（tool_use 实现）

按照培养方案 v3 要求重做的旅行助手项目，实现真正的 tool_use 循环。

## 什么是 tool_use？

**普通对话**（之前的文本工具箱）：
```
用户：东京天气怎么样？
LLM：东京今天天气晴朗... （编造的答案）
```

**tool_use 对话**（本项目）：
```
用户：东京天气怎么样？
LLM 思考：我需要调用 get_weather("东京")
系统：执行工具 → 返回真实数据 {"temp": 18, "condition": "晴"}
LLM：根据真实数据回答：东京今天晴天，温度 18 度
```

## tool_use 的 4 个步骤

1. **用户输入** - "我下周去东京 3 天"
2. **LLM 决策** - "我需要调用 get_weather 工具"
3. **系统执行工具** - 真的去调用天气 API，拿到真实数据
4. **LLM 综合回答** - 用真实数据给用户答复

这就是 W3-CK2 Part B 要求复述的 4 步。

## 功能

### 3 个工具

1. **get_weather(city)** - 查询真实天气（调用 OpenWeather API）
2. **search_hotels(city, checkin_date)** - 搜索酒店（Mock 数据）
3. **search_flights(origin, destination, date)** - 搜索航班（Mock 数据）

### 核心特性

- ✅ **tool_use 循环** - LLM 自动决定何时调用工具
- ✅ **多轮对话** - 支持连续提问
- ✅ **token 追踪** - 每次调用打印 token 使用量，累计统计
- ✅ **真实数据** - 天气查询使用真实 API

## 安装和运行

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API Keys

复制 `.env.example` 为 `.env`，填入你的 API keys：

```bash
cp .env.example .env
```

编辑 `.env`：
```
OPENAI_API_KEY=your_openai_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here
```

**API Key 申请地址：**
- OpenAI: https://platform.openai.com/api-keys
- OpenWeather: https://openweathermap.org/api（免费）

### 3. 运行

```bash
python main.py
```

## 使用示例

### 示例 1：查天气（触发 tool_use）

```
👤 你: 东京天气怎么样？

🤖 正在思考...
📊 本次调用 Token 使用:
   输入: 150
   输出: 25
   总计: 175

⚙️  系统正在调用工具...
   调用工具: get_weather
   参数: {"city": "东京"}
   结果: {"city": "Tokyo", "temperature": 18, "condition": "晴", "humidity": 65}

🤖 正在综合信息...
📊 本次调用 Token 使用:
   输入: 200
   输出: 30
   总计: 230

🤖 助手: 东京今天天气晴朗，温度 18 度，湿度 65%。
```

### 示例 2：多轮对话

```
👤 你: 我下周去东京 3 天

🤖 助手: 太好了！我可以帮你查询东京的天气、酒店和航班信息。你想了解哪方面？

👤 你: 天气怎么样？

⚙️  系统正在调用工具...
   调用工具: get_weather
   参数: {"city": "东京"}

🤖 助手: 东京今天天气晴朗，温度 18 度...

👤 你: 帮我找酒店

⚙️  系统正在调用工具...
   调用工具: search_hotels
   参数: {"city": "东京", "checkin_date": "2026-05-01"}

🤖 助手: 为你找到以下酒店：
1. 东京希尔顿酒店 - 1200元/晚，评分 4.5
2. 新宿王子大饭店 - 800元/晚，评分 4.2
...
```

## 代码结构

```
cc-week3-travel-assistant/
├── main.py          # 主程序，实现 tool_use 循环
├── tools.py         # 工具函数定义
├── requirements.txt # 依赖
├── .env.example     # 环境变量示例
├── .gitignore       # Git 忽略文件
└── README.md        # 本文件
```

## tool_use 循环的实现（核心代码）

```python
def chat_with_tools(messages):
    # 1. 第一次调用 LLM
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=messages,
        tools=TOOLS,  # 告诉 LLM 有哪些工具可用
        tool_choice="auto"  # 让 LLM 自己决定是否调用工具
    )

    # 2. 检查 LLM 是否要调用工具
    if response.choices[0].message.tool_calls:
        # 3. 执行工具
        for tool_call in response.choices[0].message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)
            function_response = TOOL_FUNCTIONS[function_name](**function_args)

            # 4. 把工具结果返回给 LLM
            messages.append({
                "role": "tool",
                "name": function_name,
                "content": json.dumps(function_response)
            })

        # 5. 第二次调用 LLM，让它综合工具结果回答
        second_response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages
        )

        return second_response.choices[0].message.content
```

## Token 追踪

每次 LLM 调用都会打印：
- **输入 tokens**（prompt_tokens）
- **输出 tokens**（completion_tokens）
- **总计 tokens**（total_tokens）
- **累计统计**

这符合 W3-CK2 Part A 的要求。

## 与 W3 原版的对比

| 项目 | 原版 (ai-toolbox) | 重做版 (本项目) |
|------|------------------|----------------|
| 项目类型 | 文本工具箱 | 旅行助手 ✅ |
| tool_use | 无 | 有 ✅ |
| 多轮对话 | 单轮 | 多轮 ✅ |
| 真实数据 | 无 | 天气 API ✅ |
| Token 追踪 | 无 | 有 ✅ |
| 工具数量 | 0 | 3 ✅ |

## 符合 W3 验收标准

- ✅ W3-CK1：能跑 5 轮对话（"我下周去东京 3 天" → 查天气 → 订酒店 → 看航班 → 总结）
- ✅ W3-CK2 Part A：token 追踪，每次调用打印使用量
- ✅ W3-CK2 Part B：能复述 tool_use 4 步（见上面"什么是 tool_use"）
- ✅ W3-CK3：能画 user journey（用户输入 → LLM 思考 → 调用工具 → 综合回答）

## 学到了什么

1. **tool_use 的本质**：让 LLM 能调用真实工具，而不是编造答案
2. **工具定义**：用 JSON schema 描述工具的名称、参数、作用
3. **循环逻辑**：LLM 决策 → 执行工具 → 返回结果 → LLM 综合
4. **token 管理**：每次调用都有成本，需要追踪
5. **多轮对话**：维护消息历史，让 LLM 记住上下文

## 下一步

这个项目是后续所有 LLM 应用的基础：
- W4：LLM 应用对比
- W8：AI 简历评估全栈
- W11：陌生领域抽签（播客转录+摘要+搜索）

掌握 tool_use 是成为 AI 协作产品经理的核心技能。
