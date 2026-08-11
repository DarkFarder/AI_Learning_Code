from openai import OpenAI
from dotenv import load_dotenv,find_dotenv
_=load_dotenv(find_dotenv())
client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama"
)
def get_openai_chat_result(prompt, model="qwen3:1.7b"):
    messages = [{"role": "user", "content": prompt}]
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0
    )
    return result.choices[0].message.content
#任务描述
instruction="""
你的任务是识别用户对手机流量套餐产品的选择条件
每种流量套餐产品包含三个属性:名称(name),月费价格(price),月流量(data)
根据用户输入,识别用户在上述三种属性上的倾向
"""
output_format="""
以JSON格式输出
1.name字段的取值为string类型,取值必须为以下之一:经济套餐,畅游套餐,无限套餐,校园套餐,或null
2.price字段的取值为一个结构体或null,包含两个字段:
(1) operator,string类型,取值范围:'<='(小于等于),'>='(大于等于),'=='(等于)
(2) value,int类型
3.data字段的取值为一个结构体或null,包含两个字段:
(1) operator,string类型,取值范围:'<='(小于等于),'>='(大于等于),'=='(等于)
(2) value,int类型或string类型,string类型只能是'无上限'
4.用户的意图可以包含按price或data排序,以sort字段标识,取值为一个结构体:
(1) 结构体中以"ordering"="descend"表示降序排序,以"value"字段存储待排序的字段
(2) 结构体中以"ordering"="ascend"表示升序排序,以"value"字段存储待排序的字段 

只输出中只包含用户提及的字段,不要猜测任何用户未直接提及的字段,不输出值为null的字段
"""
#给例子很常用,效果特别好
examples="""
便宜的套餐:{"sort":{"ordering":"ascend","value":"price"}}
有没有不限流量的:{"data":{"operator":"==","value":"无上限"}}
流量大的:{"sort":{"ordering":"descend","value":"data"}}
100G以上流量的最便宜的是哪个:{"sort":{"ordering":"ascend","value":"price"},"data":{"operator":">=","value":100}}
月费不超过200的:{"price":{"operator":"<=","value":200}}
就要月费180的套餐:{"price":{"operator":"==","value":180}}
经济套餐:{"name":"经济套餐"}
"""
input_text="有没有便宜的套餐"
#input_text="有没有土豪套餐"
#input_text="办个200G的套餐"
#input_text="有没有流量大的套餐"
#input_text="200元以下,流量大的套餐有什么"
#input_text="你说那个10G的套餐叫什么名字"

#prompt模版 instruction和input_text会被替换为上面的内容
prompt=f"""
{instruction}

{output_format}

{examples}

用户输入:
{input_text}
"""
result=get_openai_chat_result(prompt)
print(result)

