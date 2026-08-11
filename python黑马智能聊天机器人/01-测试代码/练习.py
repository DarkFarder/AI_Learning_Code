import streamlit as st
st.title('黑马智聊机器人')
st.divider()
with st.chat_message('assistant'):
    st.write('你好,我是黑马智聊机器人,有什么可以帮助到您的')
prompt=st.chat_input('请输入您的问题')
with st.chat_message('user'):
    st.write(prompt)
if prompt:
    with st.chat_message('assistant'):
        st.write('很高兴帮助您')





