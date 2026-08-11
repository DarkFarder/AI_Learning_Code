from http import client

import ollama
client=ollama.Client('http://127.0.0.1:11434/')
def get_ollama_chat_result(messages):
    result=client.chat(
        model='qwen3:1.7b',
        messages=messages,
        stream=False
    )
    return result.message.content
#测试
if __name__ == '__main__':
    messages=[{'role':'user','content':'我是谁'}]
    data=get_ollama_chat_result(messages)
    print(data)