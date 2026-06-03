import streamlit as st
import requests
import datetime
import random
import pandas as pd

# 火山API信息不变
API_KEY = "ark-3c05f9e5-0dbb-4c43-a735-5f5c4aef09ae-fec00"
MODEL_ID = "doubao-seed-2-0-lite-260428"
API_URL = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"

st.set_page_config(page_title="吹风机文案对话", layout="wide")

# 初始化变量
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "turn_count" not in st.session_state:
    st.session_state.turn_count = 0
if "user_id" not in st.session_state:
    st.session_state.user_id = f"USER_{random.randint(100000,999999)}"
if "saved" not in st.session_state:
    st.session_state.saved = False

# 【修改1：超时从30改成60秒，增加等待时间】
def get_ai_reply(user_msg):
    history = st.session_state.chat_history.copy()
    sys_msg = [{"role":"system","content":"你是广告文案助手，为高速速干吹风机创作宣传语，提供创意文案与修改建议。"}]
    all_msg = sys_msg + history + [{"role":"user","content":user_msg}]
    headers = {"Authorization":f"Bearer {API_KEY}","Content-Type":"application/json"}
    payload = {"model":MODEL_ID,"messages":all_msg,"temperature":0.8}
    try:
        # 超时改成60秒
        res = requests.post(API_URL,headers=headers,json=payload,timeout=60)
        res.raise_for_status()
        return res.json()["choices"][0]["message"]["content"]
    except Exception as e:
        return f"接口出错：{str(e)}"

# 页面布局
st.title("💬 与AI助手对话，创作吹风机宣传语")
st.info(f"用户编号：{st.session_state.user_id}｜需要≥3轮才可保存数据")
st.divider()

chat_box = st.container(border=True)
with chat_box:
    for item in st.session_state.chat_history:
        if item["role"]=="user":
            st.chat_message("user").write(item["content"])
        else:
            st.chat_message("assistant").write(item["content"])

with st.form("input_form",clear_on_submit=True):
    user_input = st.text_input("请输入提问：")
    send = st.form_submit_button("发送消息")

if send and user_input.strip() and not st.session_state.saved:
    st.session_state.chat_history.append({"role":"user","content":user_input.strip()})
    st.session_state.turn_count +=1
    with st.spinner("AI正在加载，等待60秒……"):
        ai_res = get_ai_reply(user_input.strip())
    st.session_state.chat_history.append({"role":"assistant","content":ai_res})
    st.rerun()

st.divider()
now = st.session_state.turn_count
st.info(f"当前对话轮次：{now}/最少3轮")

c1,c2 = st.columns(2)
with c1:
    save_btn = st.button("📥保存对话数据",type="primary",disabled=(now<3 or st.session_state.saved))
with c2:
    clear_btn = st.button("🗑️清空全部对话")

if save_btn:
    all_txt = "\n".join(f'{i["role"]}:{i["content"]}' for i in st.session_state.chat_history)
    save_dict = {
        "user_id":st.session_state.user_id,
        "turns":now,
        "dialog":all_txt,
        "save_time":datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    df = pd.DataFrame([save_dict])
    try:
        old = pd.read_csv("hairdryer_all.csv",encoding="utf-8-sig")
        df = pd.concat([old,df],ignore_index=True)
    except:
        pass
    df.to_csv("hairdryer_all.csv",index=False,encoding="utf-8-sig")
    st.session_state.saved = True
    st.success("✅保存成功！")

if clear_btn:
    st.session_state.chat_history=[]
    st.session_state.turn_count=0
    st.session_state.saved=False
    st.rerun()

if st.session_state.saved:
    if st.button("🔄开启新一轮实验"):
        st.session_state.chat_history=[]
        st.session_state.turn_count=0
        st.session_state.saved=False
        st.rerun()