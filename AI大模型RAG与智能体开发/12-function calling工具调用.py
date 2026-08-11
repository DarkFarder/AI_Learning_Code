from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import json

_ = load_dotenv(find_dotenv())

client = OpenAI(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")


# ==========================================
# 1. 定义一个真实的 Python 函数（用来模拟获取天气）
# ==========================================
def get_current_weather(location, unit="celsius"):
    """真实的业务逻辑，这里可以用 requests 请求真正的天气 API"""
    print(f"\n[系统内部] 正在调用真实的天气接口，查询地点: {location}...")
    # 这里直接返回死数据模拟真实 API 返回
    if "北京" in location:
        return json.dumps({"location": location, "temperature": 25, "unit": unit})
    elif "上海" in location:
        return json.dumps({"location": location, "temperature": 28, "unit": unit})
    else:
        return json.dumps({"location": location, "temperature": 22, "unit": unit})


# ==========================================
# 2. 把函数告诉大模型（Tools 定义）
# ==========================================
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_current_weather",
            "description": "获取指定地点的当前天气信息",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {
                        "type": "string",
                        "description": "城市名称，例如：北京、上海"
                    },
                    "unit": {
                        "type": "string",
                        "enum": ["celsius", "fahrenheit"],
                        "description": "温度单位"
                    }
                },
                "required": ["location"]  # 必填参数
            }
        }
    }
]


# ==========================================
# 3. 完整的业务执行流程
# ==========================================
def run_conversation(user_query):
    # 第一步：把用户提问和工具定义发给大模型
    messages = [{"role": "user", "content": user_query}]

    response = client.chat.completions.create(
        model="qwen3.7-max",
        messages=messages,
        tools=tools,  # 把工具规则传入
        tool_choice="auto",  # 让大模型自己决定是否触发工具
    )

    response_message = response.choices[0].message
    tool_calls = response_message.tool_calls

    # 第二步：判断大模型是否想调用函数
    if tool_calls:
        # 把大模型的"请求"追加到历史记录里
        messages.append(response_message)

        # 遍历大模型请求调用的函数列表（一次可能调多个）
        for tool_call in tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)

            # 根据函数名，实际去执行我们写的 Python 函数
            if function_name == "get_current_weather":
                function_response = get_current_weather(
                    location=function_args.get("location"),
                    unit=function_args.get("unit", "celsius")
                )
                # 第三步：把真实的执行结果，当成 assistant 的回复塞给大模型
                messages.append({
                    "tool_call_id": tool_call.id,
                    "role": "tool",
                    "name": function_name,
                    "content": function_response,
                })

        # 第四步：大模型拿到真实数据后，生成最终给用户的自然语言回复
        second_response = client.chat.completions.create(
            model="qwen3.7-max",
            messages=messages,
        )
        return second_response.choices[0].message.content

    # 如果大模型没想调用函数，直接输出文字
    return response_message.content


# ==========================================
# 4. 运行测试
# ==========================================
if __name__ == '__main__':
    user_query = "北京今天天气怎么样？"
    print(f"用户提问: {user_query}")
    final_answer = run_conversation(user_query)
    print(f"大模型最终回答: {final_answer}")