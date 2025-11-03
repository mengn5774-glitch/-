import streamlit as st
from PIL import Image
import requests
import json
import io

# --- 后端核心逻辑 (直接从app.py移植过来) ---
# 我们不再需要Flask，但百度AI的逻辑是完全一样的
from aip import AipOcr
import re
import hashlib
from gtts import gTTS
import os

# 百度AI配置
API_KEY = 'sLx8DTQbcdt4Cc6fAzH4suP9'
SECRET_KEY = 'itjXaxsl6VZXVh319dCCeCqDsTB7rs0R'
APP_ID = '123456' 
client = AipOcr(APP_ID, API_KEY, SECRET_KEY)

# 语音文件保存目录
STATIC_FOLDER = 'static'
if not os.path.exists(STATIC_FOLDER):
    os.makedirs(STATIC_FOLDER)

# 核心识别与分词函数
def process_image_with_baidu_ai(image_bytes):
    try:
        result = client.basicAccurate(image_bytes)
        if 'words_result' in result:
            full_text = "\n".join([item['words'] for item in result['words_result']])
            lines = full_text.strip().split('\n')
            final_words = []
            for line in lines:
                words_in_line = re.split(r'\s+', line.strip())
                for word in words_in_line:
                    cleaned_word = re.sub(r'^\d+\s*', '', word).strip()
                    if len(cleaned_word) >= 2:
                        final_words.append(cleaned_word)
            return final_words
        else:
            return None
    except Exception as e:
        st.error(f"百度AI识别出错: {e}")
        return None

# 语音生成函数
def generate_speech_file(text):
    try:
        filename = hashlib.md5(text.encode()).hexdigest() + ".mp3"
        filepath = os.path.join(STATIC_FOLDER, filename)
        if not os.path.exists(filepath):
            tts = gTTS(text=text, lang='zh-cn')
            tts.save(filepath)
        return filepath
    except Exception as e:
        st.error(f"语音生成出错: {e}")
        return None

# --- Streamlit 界面 ---

st.set_page_config(page_title="智能默写助手", page_icon="🎓")

st.title("🎓 智能默写助手")
st.write("拍照上传，即可开始听写！")

# 初始化Session State，用于在页面刷新之间保存数据
if 'word_list' not in st.session_state:
    st.session_state.word_list = []
if 'current_index' not in st.session_state:
    st.session_state.current_index = 0
if 'app_state' not in st.session_state:
    st.session_state.app_state = "upload" # 'upload', 'dictating', 'finished'

# 状态一：上传界面
if st.session_state.app_state == "upload":
    uploaded_file = st.file_uploader("请选择一张词语图片...", type=["jpg", "jpeg", "png"])
    
    if uploaded_file is not None:
        with st.spinner('正在努力识别中，请稍候...'):
            # 直接在内存中处理图片，更高效
            image_bytes = uploaded_file.getvalue()
            words = process_image_with_baidu_ai(image_bytes)
            
            if words:
                st.session_state.word_list = words
                st.session_state.current_index = 0
                st.session_state.app_state = "dictating"
                st.experimental_rerun() # 立即刷新页面进入下一个状态
            else:
                st.error("图片识别失败，请尝试更清晰的图片。")

# 状态二：听写界面
if st.session_state.app_state == "dictating":
    total_words = len(st.session_state.word_list)
    current_idx = st.session_state.current_index
    current_word = st.session_state.word_list[current_idx]

    st.progress((current_idx + 1) / total_words)
    st.write(f"第 {current_idx + 1} 个 / 共 {total_words} 个")
    
    st.header(current_word)
    
    # 自动播放语音
    audio_file_path = generate_speech_file(current_word)
    if audio_file_path:
        st.audio(audio_file_path, format='audio/mp3', start_time=0)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔁 重复", use_container_width=True):
            st.experimental_rerun() # 刷新即可重新播放
    with col2:
        if st.button("下一个 👉", type="primary", use_container_width=True):
            if st.session_state.current_index < total_words - 1:
                st.session_state.current_index += 1
            else:
                st.session_state.app_state = "finished"
            st.experimental_rerun()

    if st.button("重新开始"):
        st.session_state.app_state = "upload"
        st.experimental_rerun()

# 状态三：完成界面
if st.session_state.app_state == "finished":
    st.balloons()
    st.success("🎉 恭喜！已全部听写完毕！非常棒！")
    if st.button("再来一次"):
        st.session_state.app_state = "upload"
        st.experimental_rerun()