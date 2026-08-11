# -*- coding: utf-8 -*-
"""
标准 Prompt 工程模板
适用场景：从用户输入中提取结构化信息（JSON）
使用模型：阿里云 qwen3.7-max（也可换 Ollama/OpenAI）
"""

import json
from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import os

# ========== 1. 环境配置 ==========
_ = load_dotenv(find_dotenv())   # 从 .env 加载 OPENAI_API_KEY

client = OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",  # 阿里云
    # 如果换 Ollama，改为 base_url="http://localhost:11434/v1", api_key="ollama"
)

# ========== 2. 定义 Prompt 各部分（工程化拆解） ==========

# 2.1 系统指令（System Prompt）—— 定义角色和全局规则
SYSTEM_PROMPT = """你是一个智能意图解析助手。
你的任务是从用户的自然语言输入中，提取出关于“手机流量套餐”的选择条件。
你必须严格遵守以下规则：
- 只提取用户明确提及的信息，不猜测、不补全。
- 以 JSON 格式输出结果，字段说明见下方。
"""

# 2.2 输出格式定义（告诉模型怎么组织答案）
OUTPUT_FORMAT = """
输出 JSON 包含以下可选字段（只输出用户提及的）：
- name: string, 可选值 "经济套餐", "畅游套餐", "无限套餐", "校园套餐"
- price: {"operator": "<=" | ">=" | "==", "value": int}   # 价格条件
- data: {"operator": "<=" | ">=" | "==", "value": int | "无上限"}   # 流量条件
- sort: {"ordering": "ascend" | "descend", "value": "price" | "data"}   # 排序
"""

# 2.3 少样本示例（Few-shot Examples）—— 让模型学会如何映射
FEW_SHOT_EXAMPLES = """
用户输入：便宜的套餐
输出：{"sort": {"ordering": "ascend", "value": "price"}}

用户输入：有没有不限流量的
输出：{"data": {"operator": "==", "value": "无上限"}}

用户输入：100G以上流量的最便宜的是哪个
输出：{"sort": {"ordering": "ascend", "value": "price"}, "data": {"operator": ">=", "value": 100}}

用户输入：月费不超过200的
输出：{"price": {"operator": "<=", "value": 200}}
"""

# 2.4 实际用户输入（可以动态改变）
user_input = "有没有便宜的套餐"   # 这里可以换成 input() 或 Streamlit 传参

# ========== 3. 组装最终的 messages（角色分离） ==========
messages = [
    {"role": "system", "content": SYSTEM_PROMPT},           # 系统规则
    {"role": "user", "content": FEW_SHOT_EXAMPLES},        # 示例（也可以放在 system 里，但放 user 更灵活）
    {"role": "user", "content": f"用户输入：{user_input}"}   # 真正的问题
]

# 如果你希望把示例放在 assistant 角色中，也可以这样：
# messages = [
#     {"role": "system", "content": SYSTEM_PROMPT},
#     {"role": "user", "content": "便宜的套餐"},
#     {"role": "assistant", "content": '{"sort": {"ordering": "ascend", "value": "price"}}'},
#     {"role": "user", "content": user_input}
# ]

# ========== 4. 调用模型 ==========
response = client.chat.completions.create(
    model="qwen3.7-max",
    messages=messages,
    temperature=0,                     # 0 表示最确定，适合结构化抽取
    extra_body={"result_format": "message"},  # 阿里云特殊参数
    stream=False                       # 如果想看流式，改为 True 并循环
)

# ========== 5. 处理返回结果 ==========
raw_output = response.choices[0].message.content
print("原始返回：", raw_output)

# 可选：解析 JSON，方便后续程序使用
try:
    parsed = json.loads(raw_output)
    print("解析后的字典：", parsed)
    print("排序条件：", parsed.get("sort"))
except json.JSONDecodeError:
    print("返回的不是有效 JSON，请检查提示词或模型输出")