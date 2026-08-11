from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import json

# ===== 环境初始化 =====
_ = load_dotenv(find_dotenv())
client = OpenAI(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")


# =========================================================
# 1. 底层服务层（只负责流式请求，不参与业务）
# =========================================================
def get_stream_response(messages):
    response = client.chat.completions.create(
        model="qwen3.7-max",
        messages=messages,
        extra_body={"result_format": "message"},
        stream=True
    )
    for chunk in response:
        if chunk.choices:
            delta_content = chunk.choices[0].delta.content
            if delta_content is not None:
                yield delta_content


# =========================================================
# 2. 业务 Prompt 工程层（专门构建少样本和 JSON 约束）
# =========================================================
def build_extraction_prompt(user_input):
    # 定义抽取的 Schema
    schema = {"日期": "", "股票名称": "", "开盘价": "", "收盘价": "", "成交量": ""}
    schema_str = json.dumps(schema, ensure_ascii=False)

    system_prompt = "你帮我完成信息抽取，我给你句子，你抽取(schema)信息，按json字符串输出，如果某些信息不存在，用“原文未提及”表示。请参考如下示例："

    examples = [
        {
            "user": "2023-01-10, 股市震荡。股票强大科技A股今日开盘价100人民币，一度攀升至105人民币，随后回落至98人民币，最终以102人民币收盘，成交量达到520000。",
            "assistant": json.dumps({"日期": "2023-01-10", "股票名称": "强大科技A股", "开盘价": "100人民币", "收盘价": "102人民币", "成交量": "520000"},ensure_ascii=False)},
        {
            "user": "2024-05-16, 股市利好。股票英伟达美股今日开盘价105美元，一度攀升至109美元，随后回落至100美元，最终以116美元收盘，成交量达到356000。",
            "assistant": json.dumps({"日期": "2024-05-16", "股票名称": "英伟达美股", "开盘价": "105美元", "收盘价": "116美元", "成交量": "356000"},ensure_ascii=False)},
    ]

    messages = [{"role": "system", "content": system_prompt}]
    for ex in examples:
        messages.append({"role": "user", "content": ex["user"]})
        messages.append({"role": "assistant", "content": ex["assistant"]})

    # ✅ 优化：明确交代需要抽取的字段，完善标点，避免大模型瞎猜
    messages.append({
        "role": "user",
        "content": f"按照上述示例，抽取这个句子的信息。需要抽取的字段为：{schema_str}。待抽取句子：{user_input}"
    })
    return messages


# =========================================================
# 3. 调用执行层（拼接、解析、归档）
# =========================================================
if __name__ == '__main__':
    questions = [
        "2025-06-16, 股市利好。股票传智教育A股今日开盘价66人民币，一度攀升至70人民币，随后回落至65人民币，最终以68人民币收盘，成交量达到123000。",
        "2025-06-16, 股市利好。股票微软美股今日开盘价200人民币，一度攀升至211人民币，随后回落至201人民币，最终以206人民币收盘。"
    ]

    print("--- 开始执行信息提取测试 ---")
    for idx, q in enumerate(questions, 1):
        print(f"\n📝 问题 {idx}: {q}")
        print("🗂️ 提取结果: ", end="")

        final_messages = build_extraction_prompt(q)

        full_response = ""
        for text in get_stream_response(final_messages):
            print(text, end="", flush=True)
            full_response += text
        print(" [接收完毕]")

        # ✅ 核心：将流式字符串转为 Python 字典并结构化展示
        try:
            parsed_data = json.loads(full_response.strip())
            print(f"\n✅ 解析后的结构化数据字典：")
            print(f"   📅 日期: {parsed_data.get('日期', '未提及')}")
            print(f"   🏢 股票名称: {parsed_data.get('股票名称', '未提及')}")
            print(f"   📈 开盘价: {parsed_data.get('开盘价', '未提及')}")
            print(f"   📉 收盘价: {parsed_data.get('收盘价', '未提及')}")
            print(f"   📊 成交量: {parsed_data.get('成交量', '未提及')}")

        except json.JSONDecodeError:
            print("\n❌ 错误：大模型输出的 JSON 格式有误，解析失败！")
            print(f"原始输出的字符串为: {full_response}")

    print("\n--- 测试结束 ---")