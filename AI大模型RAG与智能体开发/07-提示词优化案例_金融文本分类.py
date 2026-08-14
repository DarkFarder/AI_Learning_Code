from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import json
from datetime import datetime
# ===== 环境初始化 =====
_ = load_dotenv(find_dotenv())
client = OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)


# =========================================================
# 1. 底层服务层（只负责网络请求，不关注业务内容）
# =========================================================
def log_time():
    """打印当前时间"""
    print(datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


def get_stream_response(messages):
    """只负责发送请求并安全地流式产出数据"""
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


# =========================================================
# 2. 业务 Prompt 工程层（专门负责拼装提示词）
# =========================================================
def build_classification_prompt(user_input):
    system_prompt = "你是金融专家。请严格按照JSON格式输出文本的类别，类别可选：[新闻报道, 财务报告, 公司公告, 分析师报告]。不清楚的归为'不清楚类别'。"

    # 使用标准JSON作为示例，彻底消除关键词匹配带来的歧义
    examples = [
        {"user": "今日，央行发布公告宣布降息。", "assistant": json.dumps({"分类": "新闻报道"}, ensure_ascii=False)},
        {"user": "ABC公司今日发布公告称，已成功完成对XYZ公司股权的收购交易。",
         "assistant": json.dumps({"分类": "公司公告"}, ensure_ascii=False)},  # 明确改为公司公告
        {"user": "公司资产负债表显示，公司偿债能力强劲，现金流充足。",
         "assistant": json.dumps({"分类": "财务报告"}, ensure_ascii=False)},  # 明确改为财务报告
        {"user": "最新的分析报告指出，可再生能源行业预计将在未来几年经历持续增长。",
         "assistant": json.dumps({"分类": "分析师报告"}, ensure_ascii=False)}
    ]

    # 剩下的构造 messages 并返回的代码不变
    # ...
    # 拼装消息列表
    messages = [{"role": "system", "content": system_prompt}]
    for example in examples:
        messages.append({"role": "user", "content": example["user"]})
        messages.append({"role": "assistant", "content": example["assistant"]})

    # 追加当前需要提问的问题
    messages.append({"role": "user", "content": f"按照示例，回答这段文本的分类类别：{user_input}"})

    return messages


# =========================================================
# 3. 调用执行层（负责数据组装和结果打印）
# =========================================================
if __name__ == '__main__':
    questions = [
        "今日，央行发布公告宣布降准利率，以刺激经济增长。这一降息举措将影响贷款利率，并在未来几个季度内对金融市场产生影响。",
        "ABC公司今日发布公告称，已成功完成对XYZ公司股权的收购交易。本次交易是ABC公司在扩大业务范围、加强市场竞争力方面的重要举措。据悉，此次收购将进一步巩固公司的市场地位。",
        "公司资产负债表显示，公司偿债能力强劲，现金流充足，为未来投资和扩张提供了坚实的财务基础。",
        "最新的分析报告指出，可再生能源行业预计将在未来几年经历持续增长，投资者应该关注这一领域的投资机会。",
        "小明喜欢小新哟"
    ]

    print("--- 开始测试分类 ---")
    for idx, q in enumerate(questions, 1):
        print(f"\n📝 问题 {idx}: {q}")
        print("🏷️ 分类结果: ", end="")

        # 1. 业务层生成参数
        final_messages = build_classification_prompt(q)
        full_messages=""
        # 2. 底层服务发送请求，并配合外部流式打印（打字机效果）
        for text in get_stream_response(final_messages):
            print(text, end='', flush=True)
            full_messages += text
        print()  # 换行
        try:
            parsed_message = json.loads(full_messages.strip())
            print(f"\n结构化数据解析成功")
            print(f"分类结果:   -> {parsed_message.get('分类','不清楚类别')}")
        except json.JSONDecodeError:
            print(f" 警告：大模型返回的不是标准 JSON！")
            print(f" 原始返回字符串: {full_messages}")
    print("\n--- 结束测试 ---")

