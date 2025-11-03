from flask import Flask, jsonify, request, render_template
from gtts import gTTS
import os
import re
import time
from aip import AipOcr
import hashlib

# ==================== 百度AI配置 (保持不变) ====================
API_KEY = 'sLx8DTQbcdt4Cc6fAzH4suP9'
SECRET_KEY = 'itjXaxsl6VZXVh319dCCeCqDsTB7rs0R'
APP_ID = '123456' 
client = AipOcr(APP_ID, API_KEY, SECRET_KEY)

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
STATIC_FOLDER = 'static'
if not os.path.exists(UPLOAD_FOLDER): os.makedirs(UPLOAD_FOLDER)
if not os.path.exists(STATIC_FOLDER): os.makedirs(STATIC_FOLDER)

def get_file_content(file_path):
    with open(file_path, 'rb') as fp: return fp.read()

# ==================== 核心功能函数 (智能分词终极版) ====================
def process_image_with_baidu_ai(image_path):
    print(f"[{time.ctime()}] --- 开始使用百度AI处理图片: {image_path} ---")
    try:
        image_content = get_file_content(image_path)
        # 这次我们使用 "通用文字识别（高精度版）"
        # 它返回的结果更结构化，能更好地区分空格
        options = {}
        options["detect_direction"] = "true"
        options["probability"] = "true"
        result = client.basicAccurate(image_content, options)

        if 'words_result' in result:
            # 1. 先把所有识别出的行，用换行符连接起来
            full_text = "\n".join([item['words'] for item in result['words_result']])
            print(f"[{time.ctime()}] 步骤2: 百度AI识别出的原始文本是: \n---\n{full_text}\n---")

            # 2. 智能分词最终章
            final_words = []
            
            # 先按行分割
            lines = full_text.strip().split('\n')
            
            for line in lines:
                # 再用一个或多个空格，对每一行进行分割
                # 这样就能完美处理 "暴露无遗 沮丧" 这种情况
                words_in_line = re.split(r'\s+', line.strip())
                
                for word in words_in_line:
                    # 过滤掉数字编号和空字符串
                    cleaned_word = re.sub(r'^\d+\s*', '', word).strip()
                    if len(cleaned_word) >= 2:
                        final_words.append(cleaned_word)
            
            print(f"[{time.ctime()}] 步骤3: 分词完成，得到的词组列表是: {final_words}")
            return final_words
        else:
            print(f"[{time.ctime()}] 错误: 百度AI返回的结果中没有'words_result'。返回内容: {result}")
            return None
    except Exception as e:
        print(f"!!! 调用百度AI时发生严重错误: {e} !!!")
        return None
# ========================================================================

# --- API接口及其他 (完全保持不变) ---
@app.route('/process_image', methods=['POST'])
def process_image_endpoint():
    if 'file' not in request.files: return jsonify({"error": "请求中没有文件部分"}), 400
    file = request.files['file']
    if file.filename == '': return jsonify({"error": "没有选择文件"}), 400
    if file:
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)
        word_list = process_image_with_baidu_ai(filepath)
        if word_list is not None:
            return jsonify({ "message": "图片处理成功！", "words": word_list })
        else:
            return jsonify({"error": "处理图片时发生内部错误"}), 500

@app.route('/speak', methods=['POST'])
def speak_endpoint():
    data = request.json
    text_to_speak = data.get('text')
    if not text_to_speak: return jsonify({"error": "没有提供文本"}), 400
    try:
        filename = hashlib.md5(text_to_speak.encode()).hexdigest() + ".mp3"
        filepath = os.path.join(STATIC_FOLDER, filename)
        if not os.path.exists(filepath):
            tts = gTTS(text=text_to_speak, lang='zh-cn')
            tts.save(filepath)
        return jsonify({"audio_url": "/static/" + filename})
    except Exception as e:
        return jsonify({"error": "语音生成失败"}), 500

@app.route('/')
def home():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)