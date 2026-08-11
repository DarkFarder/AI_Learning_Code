from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
_ = load_dotenv(find_dotenv())

client = OpenAI(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")

def get_ali_chat_result(messages):
    response = client.chat.completions.create(
        model="qwen3.7-max",
        messages=messages,  # ✅ 修复1：使用传入的 messages 参数，不要硬编码
        extra_body={"result_format": "message"},
        stream=True
    )
    for chunk in response:
        if chunk.choices:
            delta_content = chunk.choices[0].delta.content
            if delta_content is not None:
                yield delta_content
if __name__ == '__main__':
    # ✅ 修复2：在外部调用之前，必须先定义这个 `messages` 变量
    my_messages = [
        {'role': 'system', 'content': '你是一个python编程专家,并且回答简洁'},
        {'role': 'assistant', 'content': '好的,你是编程专家,你要问什么?'},
        {'role': 'user', 'content': '输出1-10数字,使用python代码'}
    ]

    # ✅ 修复3：把定义好的 my_messages 传进去
    for text in get_ali_chat_result(my_messages):
        print(text, end=' ', flush=True)