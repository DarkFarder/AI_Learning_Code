from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import json
from datetime import datetime
# ===== 环境初始化 =====
_ = load_dotenv(find_dotenv())
client = OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
def log_time():
    """打印当前时间"""
    print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

def get_stream_response(messages):
    log_time()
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


def build_classification_prompt(user_input_sentences):
    # ✅ 1. 修改系统提示词，明确要求 JSON 格式
    demo_str={'匹配':'是'}
    demo_json=json.dumps(demo_str, ensure_ascii=False)
    system_prompt =f'你帮我完成文本匹配，我给你2个句子。请严格按照JSON格式输出：{demo_json}或者将"是"替换为"不是"。'
    examples = {
    "是": [
        ("公司ABC发布了季度财报，显示盈利增长。", "财报披露，公司ABC利润上升。"),
        ("公司ITCAST发布了年度财报，显示盈利大幅度增长。", "财报披露，公司ITCAST更赚钱了。"),
    ],
    "不是": [
        ("黄金价格下跌，投资者抛售。", "外汇市场交易创下新高。"),
        ("央行降息，刺激经济增长。", "新能源技术的创新。"),
    ]
}

    messages = [{"role": "system", "content": system_prompt}]
    for key,values in examples.items():
        for t in values:
            messages.append({"role": "user", "content":f'句子1:[{t[0]}],句子2:[{t[1]}]'})
            # 使用 json.dumps 强制把示例变成 JSON 字符串
            json_answer = json.dumps({"匹配": key}, ensure_ascii=False)
            messages.append({"role": "assistant", "content": json_answer})

    # 追加实际的提问
    messages.append(
        {"role": "user", "content": f"句子1:[{user_input_sentences[0]}], 句子2:[{user_input_sentences[1]}],请直接输出纯JSON,不要包含任何解释性文字"}
    )
    return messages


if __name__ == "__main__":
    questions = [
        ("房地产市场遇冷，利率上升对房地产有一定冲击。", "未来智能城市的建设趋势增加明显。"),
        ("油价大幅下跌，能源公司面临挑战。", "未来智能城市的建设趋势增加明显。"),
        ("股票市场今日大涨，投资者乐观。", "持续上升的市场让投资者感到满意。")
    ]
    print("----- 开始测试 ----")

    for idx, q in enumerate(questions, 1):
        print(f"\n--- 问题 {idx} ---")
        print(f"📝 句子1: {q[0]}")
        print(f"📝 句子2: {q[1]}")
        print("✅ 匹配结果: ", end="")

        final_messages = build_classification_prompt(q)

        # ===================================
        # ✅ 3. 加入 full_response 实现拼接
        # ===================================
        full_response = ""
        for text in get_stream_response(final_messages):
            print(text, end="", flush=True)
            full_response += text  # 在打字的同时，收集后台字符串
        print()  # 换行结束屏幕打印

        # ✅ 4. 解析并结构化输出 Python 字典
        try:
            parsed_data = json.loads(full_response.strip())
            print("📋 结构化数据解析成功：")
            print(f"   -> 识别到的结果: {parsed_data.get('匹配', '未提及')}")

        except json.JSONDecodeError:
            print(f"\n❌ 警告：大模型返回的不是标准 JSON！")
            print(f"  原始返回字符串：{full_response}")

    print("---- 测试结束 -----")