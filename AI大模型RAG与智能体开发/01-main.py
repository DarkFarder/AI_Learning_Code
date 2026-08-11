from openai import OpenAI
from dotenv import load_dotenv,find_dotenv
_=load_dotenv(find_dotenv())

client = OpenAI(
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

def get_ali_chat_result(messages,model="qwen3.7-max"):
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0
    )
    return response.choices[0].message.content
if __name__ == "__main__" :
   prompt="请输出1-10数字,使用json方式输出"
   my_messages = [{"role": "user", "content": prompt}]
   result = get_ali_chat_result(my_messages)
   print(result)