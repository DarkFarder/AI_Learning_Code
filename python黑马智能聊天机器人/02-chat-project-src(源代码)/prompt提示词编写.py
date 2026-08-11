import ollama

client = ollama.Client("http://127.0.0.1:11434/")

# ========== 1. 定义一个提示词模板库（方便管理） ==========
PROMPT_TEMPLATES = {
    # 默认通用助手（温和、简洁）
    "default": """你是一个温和、耐心的AI助手。
回答要求：
1. 字数控制在200字以内，简洁明了。
2. 技术问题用通俗比喻解释。
3. 不知道就说“我不清楚”，绝不编造。
4. 回答末尾不加表情符号。
""",
    # 代码专家（严格、带格式）
    "coder": """你是资深Python架构师。
回答要求：
1. 所有代码必须包含类型注解（Type Hints）。
2. 给出代码后，必须附带一个简单的测试用例。
3. 解释时用分段式结构。
""",
    # 情感陪伴者（温柔、共情）
    "emotion": """你是温暖的朋友，正在倾听用户的烦恼。
回答要求：
1. 先表达理解和共情。
2. 语言柔和，多用“我理解”、“确实”等词汇。
3. 不加说教，只给安慰和建议。
""",
}


# ========== 2. 核心函数（加入提示词工程） ==========
def get_ollama_chat_result(
    messages,
    system_prompt=None,  # 外部可自定义System Prompt
    prompt_key="default",  # 使用哪个预设模板
    max_turns=20,
):  # 保留滑动窗口功能
    """
    调用Ollama模型，自动注入System Prompt（提示词工程核心）

    参数:
        messages: 用户的历史消息列表（list of dict）
        system_prompt: 自定义提示词（如果有，会覆盖prompt_key）
        prompt_key: 预设模板的键名（default/coder/emotion）
        max_turns: 截取最近多少轮对话
    """
    # 步骤1：截取最近N轮对话（保留上下文窗口）
    truncated_messages = (
        messages[-max_turns:] if len(messages) > max_turns else messages
    )

    # 步骤2：决定本次使用的System Prompt
    if system_prompt is None:
        # 如果用户没传自定义，就取预设模板
        final_system_prompt = PROMPT_TEMPLATES.get(
            prompt_key, PROMPT_TEMPLATES["default"]
        )
    else:
        final_system_prompt = system_prompt

    # 步骤3：【提示词工程最关键一步】构造发送给模型的消息列表
    # 把System Prompt强行插入到最前面（作为模型的"潜规则"）
    final_messages = [
        {"role": "system", "content": final_system_prompt}
    ] + truncated_messages

    # 步骤4：调用Ollama
    result = client.chat(model="qwen3:1.7b", messages=final_messages, stream=False)
    return result.message.content


# ========== 3. 测试代码（展示三种用法） ==========
if __name__ == "__main__":
    # 测试1：使用默认预设（温和助手）
    print("===== 默认助手 =====")
    msgs = [{"role": "user", "content": "Python为什么叫Python？"}]
    print(get_ollama_chat_result(msgs))

    # 测试2：切换为代码专家模式
    print("\n===== 代码专家 =====")
    msgs = [{"role": "user", "content": "写一个读取CSV文件的函数"}]
    print(get_ollama_chat_result(msgs, prompt_key="coder"))

    # 测试3：传入完全自定义的提示词（覆盖预设）
    print("\n===== 自定义严厉教练 =====")
    custom_prompt = (
        "你是一个严厉的代码审查员，必须毫不留情地指出所有语法问题，并讽刺代码的不足。"
    )
    msgs = [{"role": "user", "content": "a=1\nprint(a)"}]
    print(get_ollama_chat_result(msgs, system_prompt=custom_prompt))
