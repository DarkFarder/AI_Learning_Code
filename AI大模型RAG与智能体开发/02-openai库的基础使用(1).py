from openai import OpenAI
from dotenv import load_dotenv, find_dotenv

# 直接用绝对路径加载 .env 文件
_ = load_dotenv(find_dotenv())
client = OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
response = client.chat.completions.create(
    model="qwen3.7-max",
    messages=[
        {'role': 'system', 'content': '你是一个python编程专家,并且不说废话简单回答'},
        {'role': 'assistant', 'content': '好的,我是编程专家,并且话不多,你要问什么?'},
        {'role': 'user', 'content': '输出1-10数字,使用python代码'}
    ],
    extra_body={
            "result_format": "message"
        }
    )
print(response.choices[0].message.content)
print('-'*30)






