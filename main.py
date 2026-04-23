"""
智能旅行助手 - 实现 tool_use 循环
"""
import os
import json
from openai import OpenAI
from dotenv import load_dotenv
from tools import TOOLS, TOOL_FUNCTIONS

# 加载环境变量
load_dotenv()

# 初始化 OpenAI 客户端
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Token 统计
total_tokens = {
    "prompt_tokens": 0,
    "completion_tokens": 0,
    "total_tokens": 0
}


def print_token_usage(usage):
    """打印并累计 token 使用量"""
    print(f"\n📊 本次调用 Token 使用:")
    print(f"   输入: {usage.prompt_tokens}")
    print(f"   输出: {usage.completion_tokens}")
    print(f"   总计: {usage.total_tokens}")

    total_tokens["prompt_tokens"] += usage.prompt_tokens
    total_tokens["completion_tokens"] += usage.completion_tokens
    total_tokens["total_tokens"] += usage.total_tokens

    print(f"\n📈 累计 Token 使用:")
    print(f"   输入: {total_tokens['prompt_tokens']}")
    print(f"   输出: {total_tokens['completion_tokens']}")
    print(f"   总计: {total_tokens['total_tokens']}")


def chat_with_tools(messages):
    """
    与 LLM 对话，支持 tool_use

    这是 tool_use 循环的核心：
    1. 发送消息给 LLM
    2. 如果 LLM 要调用工具，执行工具
    3. 把工具结果返回给 LLM
    4. LLM 综合回答
    """
    print("\n🤖 正在思考...")

    # 第一次调用 LLM
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=messages,
        tools=TOOLS,
        tool_choice="auto"
    )

    # 打印 token 使用
    print_token_usage(response.usage)

    assistant_message = response.choices[0].message
    messages.append(assistant_message)

    # 检查是否需要调用工具
    if assistant_message.tool_calls:
        print("\n⚙️  系统正在调用工具...")

        for tool_call in assistant_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            print(f"\n   调用工具: {function_name}")
            print(f"   参数: {json.dumps(function_args, ensure_ascii=False)}")

            # 执行工具函数
            function_to_call = TOOL_FUNCTIONS[function_name]
            function_response = function_to_call(**function_args)

            print(f"   结果: {json.dumps(function_response, ensure_ascii=False)}")

            # 把工具结果添加到消息历史
            messages.append({
                "tool_call_id": tool_call.id,
                "role": "tool",
                "name": function_name,
                "content": json.dumps(function_response, ensure_ascii=False)
            })

        # 第二次调用 LLM，让它综合工具结果回答
        print("\n🤖 正在综合信息...")
        second_response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages
        )

        # 打印 token 使用
        print_token_usage(second_response.usage)

        final_message = second_response.choices[0].message
        messages.append(final_message)

        return final_message.content
    else:
        # 不需要调用工具，直接返回
        return assistant_message.content


def main():
    """主程序 - 多轮对话循环"""
    print("=" * 60)
    print("🌍 智能旅行助手")
    print("=" * 60)
    print("\n我可以帮你：")
    print("  - 查询城市天气")
    print("  - 搜索酒店")
    print("  - 查找航班")
    print("\n输入 'quit' 或 'exit' 退出\n")

    # 系统提示词
    messages = [
        {
            "role": "system",
            "content": "你是一个专业的旅行助手。当用户询问天气、酒店、航班等信息时，你应该使用相应的工具获取真实数据，而不是编造答案。回答要简洁、友好。"
        }
    ]

    # 多轮对话循环
    while True:
        user_input = input("\n👤 你: ").strip()

        if user_input.lower() in ['quit', 'exit', '退出']:
            print("\n👋 再见！祝你旅途愉快！")
            print(f"\n📊 本次会话总计使用 {total_tokens['total_tokens']} tokens")
            break

        if not user_input:
            continue

        # 添加用户消息
        messages.append({"role": "user", "content": user_input})

        # 调用 LLM（可能触发 tool_use）
        try:
            response = chat_with_tools(messages)
            print(f"\n🤖 助手: {response}")
        except Exception as e:
            print(f"\n❌ 错误: {e}")
            # 移除最后一条用户消息，避免重复
            messages.pop()


if __name__ == "__main__":
    # 检查环境变量
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ 错误: 请设置 OPENAI_API_KEY 环境变量")
        print("示例: export OPENAI_API_KEY=your_api_key_here")
        exit(1)

    if not os.getenv("OPENWEATHER_API_KEY"):
        print("⚠️  警告: 未设置 OPENWEATHER_API_KEY，天气查询功能将不可用")
        print("可以在 https://openweathermap.org/api 申请免费 API key")

    main()
