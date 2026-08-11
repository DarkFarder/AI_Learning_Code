from openai import OpenAI
from dotenv import load_dotenv,find_dotenv
_ = load_dotenv(find_dotenv())
client=OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)
def get_ali_chat_result(messages,on_chunk):
    response=client.chat.completions.create(
        model="qwen3.7-max",
        messages=messages,
        extra_body={"result_format":"message"},
        stream=True
    )
    for chunk in response:
        if chunk.choices:
            delta_content=chunk.choices[0].delta.content
            if delta_content is not None:
                on_chunk(delta_content)
if __name__ == '__main__':
    my_messages=[
        {'role': 'system', 'content': '你是一个python编程专家,并且回答简洁'},
        {'role': 'assistant', 'content': '好的,你是编程专家,你要问什么?'},
        {'role': 'user', 'content': '输出1-10数字,使用python代码'}
    ]
    def printer(text):
        print(text,end=' ',flush=True)

    get_ali_chat_result(my_messages,on_chunk=printer)
