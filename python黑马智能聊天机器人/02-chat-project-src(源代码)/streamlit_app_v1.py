#1.导包
import streamlit as st
import ollama_utils
#2.添加标题
st.title('黑马智聊机器人')
#3.设置分割线
st.divider()
#4.1AI开场白
st.chat_message("assistant").write('你好,我是黑马智聊机器人,有什么可以帮助您吗?')
#4.2获取用户输入的问题
prompt=st.chat_input('请输入您的问题')

#4.3展示AI的答案
if prompt:
    #如果用户先输入了问题,再展示问题
    st.chat_message("user").write(prompt)
    #todo 提前封装messages消息列表
    messages = [{'role':'user','content':prompt}]
    #todo 当问题回答比较慢的时候,可以添加一个spinner('正在思考...')
    with st.spinner('正在思考...'):
        #todo 此处要根据上述用户的问题,调用大模型获取答案
        llm_result=ollama_utils.get_ollama_chat_result(messages)
    #todo 此处直接把AI生成的答案返回到页面
    st.chat_message('assistant').write(llm_result)