from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import json
_ = load_dotenv(find_dotenv())
client = OpenAI(base_url="https://dashscope.aliyuncs.com/compatible-mode/v1")
def get_stream_response(messages):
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