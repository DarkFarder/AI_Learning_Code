import ollama
client=ollama.Client('http://127.0.0.1:11434/')
result=client.chat(
    model='qwen3:1.7b',
    messages=[{'role':'user','content':'我是谁'}
              ],
    stream=False
)
print(result.message.content)


