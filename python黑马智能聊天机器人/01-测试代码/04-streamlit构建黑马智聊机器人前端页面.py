import streamlit as st
st.title('黑马智聊机器人')
st.divider()
st.chat_message("assistant").write('你好,我是黑马智聊机器人,有什么可以帮助您吗?')
prompt=st.chat_input('请输入您的问题')
st.chat_message('user').write(prompt)
if prompt:
    st.chat_message('assistant').write('很高兴为您服务')