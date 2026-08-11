#1.导包
import streamlit as st
#Todo 注意:streamlit的文件不能右键直接运行
# streamlit运行命令:streamlit run 文件
#2.设置标题
st.title('传智教育用户注册平台')
#3.添加分割线
st.divider()
#4.
user_name=st.text_input('请输入您的姓名:')
user_psd=st.text_input('请输入您的密码:',type='password')
user_age=st.number_input('请输入您的年龄',value=18,min_value=0,max_value=100)
user_gender=st.radio('请选择性别',options=('男','女','保密'),horizontal=True)
user_bir=st.date_input('请选择生日')
user_height=st.slider('请选择身高',value=170,min_value=0,max_value=300)
if st.button('确认'):
    #打印到页面
    st.write('恭喜您,录入成功')
    #保存到本地
    with open('user_info','a',encoding='utf-8') as f:
        f.write(f"""您输入的内容是
       用户名:{user_name}
       密码:{user_psd}
       年龄:{user_age}
       性别:{user_gender}
       出生日期:{user_bir}
       身高:{user_height}     
     """)
