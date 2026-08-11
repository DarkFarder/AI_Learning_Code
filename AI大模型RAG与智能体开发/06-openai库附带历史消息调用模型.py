from openai import OpenAI
from dotenv import load_dotenv, find_dotenv

_ = load_dotenv(find_dotenv())

client = OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)
def get_ali_chat_result(messages):
    response = client.chat.completions.create(
        model="qwen3.7-max",
        messages=messages,
        extra_body={"result_format": "message"},
        stream=True
    )
    for chunk in response:
        if chunk.choices:
            delta_content=chunk.choices[0].delta.content
            if delta_content is not None:
               yield delta_content
if __name__ == '__main__':
    my_messages=[
            {'role': 'system', 'content': '你是一个AI助理,回答简洁'},
            {'role': 'user', 'content': '小明有两条宠物狗'},
            {'role': 'assistant', 'content': '好的'},
            {'role': 'user', 'content': '小红也有两条宠物狗'},
            {'role': 'assistant', 'content': '好的'},
            {'role':'user','content':'一共有几只宠物'}
        ]
    for next in get_ali_chat_result(my_messages):
        print(next,end=' ',flush=True)