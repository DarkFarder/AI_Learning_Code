#1.导包
import ollama

#2.用ollama调用本地大模型
#创建对象
client=ollama.Client('http://127.0.0.1:11434/')
#发送请求
result = client.chat(
    model='qwen3:1.7b',
    messages=[
        {'role':'user','content':'我是谁'}
    ],
    stream=False
)
print(result.message.content)