from streamlit import session_state
import streamlit as st
import os
from openai import OpenAI
from datetime import datetime
import json
#页面配置
st.set_page_config(
    page_title="AI智能伙伴",
    page_icon="🙂",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "get help": 'https://www.bilibili.com/BV1GJ411x7h7',
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "# This is a header. This is an *extremely* cool app!"
    }
)
#前期变量
default_system_prompt = "你的性格是%s，昵称是%s，请你扮演角色，和我进行对话。"
st.title(f"AI智能伙伴 — {st.session_state.get('nickname', '你的好朋友')}")

#保存对话信息函数
def save_chat_history():
    if st.session_state.chat_name:
     chat_data = {
        "nickname": st.session_state.nickname,
        "character": st.session_state.character,
        "messages": st.session_state.messages,
        "chat_name": st.session_state.chat_name
     }
#创建文件夹
    if not os.path.exists("chat_history"):
        os.makedirs("chat_history")
#保存对话到文件
    with open(f"chat_history/{st.session_state.chat_name}.json", "w", encoding="utf-8") as f:
        json.dump(chat_data, f, ensure_ascii=False, indent=4)
        
#加载会话列表函数
def load_chat_history():
    chat_list = []
    if os.path.exists("chat_history"):
        for file_name in os.listdir("chat_history"):
            if file_name.endswith(".json"):
                chat_list.append(file_name[:-5])  #去掉.json后缀
    chat_list.sort(reverse=True)  #按时间倒序排列
    return chat_list
#加载指定会话信息
def load_chat_session(chat_name):
    try:
        if os.path.exists(f"chat_history/{chat_name}.json"):
          with open(f"chat_history/{chat_name}.json", "r", encoding="utf-8") as f:
            chat_data = json.load(f)
            st.session_state.messages=chat_data["messages"]
            st.session_state.nickname=chat_data["nickname"]
            st.session_state.character=chat_data["character"]
            st.session_state.chat_name=chat_data["chat_name"]
    except Exception as e:  
        st.error(f"加载会话失败: {e}")
#删除聊天信息
def delete_chat_session(chat_name):
    try: 
        if os.path.exists(f"chat_history/{chat_name}.json"):
            os.remove(f"chat_history/{chat_name}.json")
            #如果删除当前会话则更新消息列表
            if chat_name == st.session_state.chat_name:
               st.session_state.messages = []
               st.session_state.chat_name = generate_chat_name()
    except Exception as e:
        st.error(f"删除会话失败: {e}")

#生成会话标识函数
def generate_chat_name():
    return datetime.now().strftime("%Y-%m-%d %H-%M-%S") 

#默认session_state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'nickname' not in st.session_state:
    st.session_state.nickname = "甜甜"
if 'character' not in st.session_state:
    st.session_state.character = "可爱的台湾女生"
if 'chat_name' not in st.session_state:
    st.session_state.chat_name = generate_chat_name()

#展示聊天信息
st.text("当前会话: " + st.session_state.chat_name)
for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

#AI主程序
client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com")

#左侧侧边栏
with st.sidebar:
    st.subheader("AI控制面板")
        # 新建对话：无论当前是否有消息，都应创建新会话；若有消息则先保存当前会话
    if st.button("新建对话", width="stretch", icon="✏️"):
        save_chat_history()
        # 清空消息并生成新的会话标识，然后重载页面
        st.session_state.messages = []
        st.session_state.chat_name = generate_chat_name()
        st.rerun()
    #会话历史
    st.subheader("会话历史")
    chat_list = load_chat_history()
    for chatname in chat_list:
        col1, col2 = st.columns([4, 1])
        with col1:
         if st.button(chatname,width="stretch", icon="📄",key=f"load_{chatname}",type="primary" if st.session_state.chat_name == chatname else "secondary"):
          load_chat_session(chatname)
          st.rerun()
        with col2:
         if st.button("", width="stretch", icon="❌️",key=f"delete_{chatname}"):
          delete_chat_session(chatname)
          st.rerun()
    # 重命名会话（侧边栏）
    if chat_list:
        rename_select = st.selectbox("选择要重命名的会话", chat_list, key="rename_select")
        new_name = st.text_input("新的会话名称", value=rename_select, key="rename_input")
        if st.button("重命名会话", key="rename_button"):
            old_path = os.path.join("chat_history", f"{rename_select}.json")
            new_name_sanitized = new_name.strip().replace("/", "-")
            new_path = os.path.join("chat_history", f"{new_name_sanitized}.json")

            if not new_name_sanitized:
                st.error("新名称不能为空。")
            elif not os.path.exists(old_path):
                st.error("原文件不存在或已被删除。")
            elif os.path.exists(new_path):
                st.error("目标名称已存在，请换一个名字。")
            else:
                try:
                    os.rename(old_path, new_path)
                    # 如果当前会话就是被重命名的那个，也同步 session_state
                    if st.session_state.get("chat_name") == rename_select:
                        st.session_state.chat_name = new_name_sanitized
                    st.success("重命名成功")
                    st.experimental_rerun()
                except Exception as e:
                    st.error(f"重命名失败: {e}")
    #分割线
    st.divider()
    st.subheader("伴侣信息")
    nickname = st.text_input("请输入ta的昵称", placeholder="请输入昵称", value=st.session_state.nickname)
    if nickname:
        st.session_state.nickname = nickname

    charter = st.text_area("请输入ta的设定", placeholder="请输入性格特点", value=st.session_state.character)
    if charter:
        st.session_state.character = charter

prompt = st.chat_input("今天想聊些什么呢？")
if prompt and prompt.strip():
    st.chat_message("user").write(prompt)
    # 保存用户输入
    st.session_state.messages.append({"role": "user", "content": prompt})
    #调用AI接口
    response = client.chat.completions.create(
        model="deepseek-v4-pro",
        messages=[
            {"role": "system", "content": default_system_prompt % (st.session_state.character, st.session_state.nickname)},
            *st.session_state.messages
        ],
        stream=True,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "enabled"}}
    )

    #获取AI的回答
    #answer = response.choices[0].message.content
    #print(answer)
    #st.chat_message("assistant").write(answer)
    #流式输出
    response_placeholder = st.empty()  #创建一个空组件，用于显示流式输出
    answer = ""
    for chunk in response:
        if chunk.choices[0].delta.content is not None:
            content = chunk.choices[0].delta.content
            answer += content
            response_placeholder.chat_message("assistant").write(answer + "▌")  # 显示流式输出，添加光标
    #保存用户和AI的对话信息
    st.session_state.messages.append({"role": "assistant", "content": answer})
#保存对话信息（仅在有用户输入时保存，避免在删除会话后被无意重写）
if prompt and prompt.strip():
    save_chat_history()

  
