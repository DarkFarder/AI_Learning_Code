from openai import OpenAI
from dotenv import load_dotenv,find_dotenv
_ = load_dotenv(find_dotenv())
client=OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
def get_ali_chat_result(messages):
    response=client.chat.completions.create(
        messages=messages,
        model='qwen3.7-max',
        extra_body={"result_format":"message"},
        stream=False
    )
    return response.choices[0].message.content
if __name__ == '__main__':
    my_messages=[
        {'role': 'system', 'content': '你是一个python编程专家,并且不说废话简单回答'},
        {'role': 'assistant', 'content': '好的,我是编程专家,并且话不多,你要问什么?'},
        {'role': 'user', 'content': '输出1-10数字,使用python代码'}
    ]
    result=get_ali_chat_result(my_messages)
    print(result)
