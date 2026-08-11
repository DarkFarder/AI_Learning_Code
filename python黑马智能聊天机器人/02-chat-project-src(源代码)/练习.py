import ollama_utils
import streamlit as st
st.title('黑马智聊机器人')
st.divider()
if 'messages' not in st.session_state:
    st.session_state['messages'] = []
    st.session_state['messages'].append(
        {'role':'assistant','content':'你好。我是黑马智聊机器人，有什么可以帮助到您'})
for message in st.session_state['messages']:
    with st.chat_message(message['role']):
        st.write(message['content'])
prompt=st.chat_input('请输入您的问题')
if prompt:
    with st.chat_message('user'):
        st.write(prompt)
    st.session_state['messages'].append({'role':'user','content':prompt})
    with st.spinner('思考中...'):
        llm_result= ollama_utils.get_ollama_chat_result(st.session_state['messages'][-20:])
    with st.chat_message('assistant'):
        st.write(llm_result)
    st.session_state['messages'].append({'role':'assistant','content':llm_result})


