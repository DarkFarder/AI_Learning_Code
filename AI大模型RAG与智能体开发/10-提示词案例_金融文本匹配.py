from openai import OpenAI

client = OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
    # base_url="http://localhost:11434/v1"  # 若使用 Ollama 可取消注释此行
)

# =========================================================
# 1. 构建少样本示例数据 (Few-shot Examples)
# =========================================================
examples_data = {
    "是": [
        ("公司ABC发布了季度财报，显示盈利增长。", "财报披露，公司ABC利润上升。"),
        ("公司ITCAST发布了年度财报，显示盈利大幅度增长。", "财报披露，公司ITCAST更赚钱了。"),
    ],
    "不是": [
        ("黄金价格下跌，投资者抛售。", "外汇市场交易创下新高。"),
        ("央行降息，刺激经济增长。", "新能源技术的创新。"),
    ]
}

# =========================================================
# 2. 构建待提问的测试问题 (Test Questions)
# =========================================================
questions = [
    ("房地产市场遇冷，利率上升对房地产有一定冲击。", "未来智能城市的建设趋势增加明显。"),
    ("油价大幅下跌，能源公司面临挑战。", "未来智能城市的建设趋势增加明显。"),
    ("股票市场今日大涨，投资者乐观。", "持续上升的市场让投资者感到满意。")
]

# =========================================================
# 3. 拼装 messages 对话历史（角色分离）
# =========================================================
messages = [
    {"role": "system",
     "content": "你帮我完成文本匹配，我给你2个句子，被[]包围，你判断它们是否匹配，回答是或不是，请参考如下示例："},
]

# 循环将示例数据拆解成多轮 User/Assistant 对话（少样本提示词最佳实践）
for key, value in examples_data.items():
    for t in value:
        messages.append(
            {"role": "user", "content": f"句子1：[{t[0]}], 句子2：[{t[1]}]"}
        )
        messages.append(
            {"role": "assistant", "content": key}
        )

# =========================================================
# 4. 执行测试与调用大模型
# =========================================================
for q in questions:
    # 拼接最终的提问（基础 messages + 当前需要测试的新问题）
    response = client.chat.completions.create(
        model="qwen3.7-max",
        messages=messages + [{"role": "user", "content": f"句子1：[{q[0]}], 句子2：[{q[1]}]"}],
        extra_body={"result_format": "message"}
    )

    # 打印大模型的推理结果（是 或 不是）
    print(response.choices[0].message.content)