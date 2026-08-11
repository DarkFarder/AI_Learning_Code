from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import json

# ===== 1. 环境初始化 =====
_ = load_dotenv(find_dotenv())
client = OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    # 注：如果使用 Ollama，可换为 base_url="http://localhost:11434/v1", api_key="ollama"
)


# =========================================================
# 1. 底层服务层（只负责网络请求，不负责内容拼装）
# =========================================================
def get_llm_response(messages, model="qwen3.7-max"):
    """
    只负责和API通信。接收组装好的 messages，一次性返回完整 JSON 字符串。
    因为你是做 JSON 严格提取，关闭流式 stream=False 加上 temperature=0 是最稳的写法。
    """
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0,
        # 通义千问专有的参数，保证返回纯文本消息结构
        extra_body={"result_format": "message"}
    )
    # 直接返回完整的文本
    return response.choices[0].message.content


# =========================================================
# 2. 业务 Prompt 工程层（专门负责拼装提示词）
# =========================================================
# 把配置信息作为全局常量（实际项目中通常会放在独立的 config.py 里）
INSTRUCTION = """
你的任务是识别用户对手机流量套餐产品的选择条件。
每种流量套餐产品包含三个属性: 名称(name), 月费价格(price), 月流量(data)。
根据用户输入, 识别用户在上述三种属性上的倾向。
"""

OUTPUT_FORMAT = """
以JSON格式输出。
1. name字段的取值为string类型，取值必须为以下之一: 经济套餐, 畅游套餐, 无限套餐, 校园套餐, 或null。
2. price字段的取值为一个结构体或null...
3. data字段的取值为一个结构体或null...
4. 用户的意图可以包含按price或data排序，以sort字段标识...
规则要求：只输出用户明确提及的字段，不要猜测任何用户未直接提及的字段，不输出值为null的字段。
"""

EXAMPLES_DATA = [
    {"user": "便宜的套餐", "assistant": '{"sort":{"ordering":"ascend","value":"price"}}'},
    {"user": "有没有不限流量的", "assistant": '{"data":{"operator":"==","value":"无上限"}}'},
    {"user": "流量大的", "assistant": '{"sort":{"ordering":"descend","value":"data"}}'},
    {"user": "100G以上流量的最便宜的是哪个",
     "assistant": '{"sort":{"ordering":"ascend","value":"price"},"data":{"operator":">=","value":100}}'},
    {"user": "月费不超过200的", "assistant": '{"price":{"operator":"<=","value":200}}'},
    {"user": "就要月费180的套餐", "assistant": '{"price":{"operator":"==","value":180}}'},
    {"user": "经济套餐", "assistant": '{"name":"经济套餐"}'}
]


def build_plan_prompt(user_input):
    """专门负责根据用户输入，拼装出符合大模型要求的 messages 列表"""
    messages = [
        {"role": "system", "content": f"{INSTRUCTION}\n\n{OUTPUT_FORMAT}"}
    ]
    # 加入少样本示例
    for example in EXAMPLES_DATA:
        messages.append({"role": "user", "content": example["user"]})
        messages.append({"role": "assistant", "content": example["assistant"]})
    # 加入当前提问
    messages.append({"role": "user", "content": user_input})
    return messages


# =========================================================
# 3. 调用执行层（负责数据准备和结果打印）
# =========================================================
if __name__ == '__main__':
    input_text_list = [
        "有没有便宜的套餐",  # 期望返回：{sort...}
        "有没有土豪套餐",  # 期望返回：{} 或 {"name": null} 因为都不匹配
        "办个200G的套餐",  # 期望返回：{data...}
        "有没有流量大的套餐",  # 期望返回：{sort...}
        "200元以下,流量大的套餐有什么",  # 期望返回：双条件
        "你说那个10G的套餐叫什么名字"  # 期望返回：{data...}
    ]

    print("-" * 30 + " 开始测试 " + "-" * 30)
    for query in input_text_list:
        print(f"输入: {query}")

        # 1. 调用业务层获得参数
        final_messages = build_plan_prompt(query)

        # 2. 调用底层服务获得结果
        result_json_str = get_llm_response(final_messages)

        # 3. 打印结果
        print(f"输出: {result_json_str}")
        print("-" * 50)