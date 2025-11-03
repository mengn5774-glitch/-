// --- 第一部分：获取元素 (保持不变) ---
const uploadSection = document.getElementById('upload-section');
const dictationSection = document.getElementById('dictation-section');
const loadingSpinner = document.getElementById('loading-spinner');
const imageInput = document.getElementById('image-input');
const fileNameDisplay = document.getElementById('file-name');
const progressIndicator = document.getElementById('progress-indicator');
const progressText = document.getElementById('progress-text');
const currentWordDisplay = document.getElementById('current-word');
const repeatButton = document.getElementById('repeat-button');
const nextButton = document.getElementById('next-button');
const restartButton = document.getElementById('restart-button');

// --- 第二部分：全局变量 (保持不变) ---
let words = [];
let currentIndex = -1;
let currentAudio = null; // 我们现在用它来播放MP3

// --- 第三部分：核心功能函数 (重要修改！) ---

// 1. 播放语音的函数 (已修改为播放MP3)
async function speak(text) {
    if (currentAudio) {
        currentAudio.pause();
    }
    // 显示一个小小的加载指示
    currentWordDisplay.textContent = '...'; 
    try {
        // 向我们的新 /speak 接口发送请求
        const response = await fetch('/speak', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ text: text }),
        });
        const data = await response.json();
        if (response.ok && data.audio_url) {
            // 请求成功，播放返回的MP3
            currentWordDisplay.textContent = text;
            currentAudio = new Audio(data.audio_url);
            currentAudio.play();
        } else {
            currentWordDisplay.textContent = text; // 即使播放失败，也显示文字
            alert(`语音播放失败: ${data.error || '未知错误'}`);
        }
    } catch (error) {
        currentWordDisplay.textContent = text;
        alert(`请求语音服务失败: ${error}`);
    }
}

// 2. 更新界面的函数 (保持不变)
function updateUI() {
    if (currentIndex >= 0 && currentIndex < words.length) {
        const currentWord = words[currentIndex];
        progressText.textContent = `第 ${currentIndex + 1} 个 / 共 ${words.length} 个`;
        progressIndicator.style.width = `${((currentIndex + 1) / words.length) * 100}%`;
        speak(currentWord); // 调用我们新的speak函数
    } else if (currentIndex >= words.length) {
        progressText.textContent = `🎉 恭喜！已全部听写完毕！`;
        currentWordDisplay.textContent = "非常棒！";
        nextButton.textContent = "完成";
        nextButton.disabled = true;

        repeatButton.disabled = true;
    }
}

// 3. 开始听写的函数 (保持不变)
function startDictation(wordList) {
    words = wordList;
    currentIndex = 0;
    uploadSection.classList.add('hidden');
    loadingSpinner.classList.add('hidden');
    dictationSection.classList.remove('hidden');
    nextButton.textContent = "下一个 👉";
    nextButton.disabled = false;
    repeatButton.disabled = false;
    updateUI();
}

// 4. 重置界面的函数 (保持不变)
function resetApp() {
    words = [];
    currentIndex = -1;
    imageInput.value = '';
    fileNameDisplay.textContent = '';
    dictationSection.classList.add('hidden');
    uploadSection.classList.remove('hidden');
    loadingSpinner.classList.add('hidden');
    progressIndicator.style.width = '0%';
}

// --- 第四部分：为按钮绑定事件 (保持不变) ---
imageInput.addEventListener('change', async (event) => {
    const file = event.target.files[0];
    if (!file) return;
    fileNameDisplay.textContent = `已选择: ${file.name}`;
    uploadSection.classList.add('hidden');
    loadingSpinner.classList.remove('hidden');
    const formData = new FormData();
    formData.append('file', file);
    try {
        const response = await fetch('/process_image', {
            method: 'POST',
            body: formData,
        });
        const data = await response.json();
        if (response.ok && data.words) {
            startDictation(data.words);
        } else {
            alert(`识别失败: ${data.error || '未知错误'}`);
            resetApp();
        }
    } catch (error) {
        alert(`请求失败: ${error}. 请确保后端服务正在运行。`);
        resetApp();
    }
});
nextButton.addEventListener('click', () => {
    currentIndex++;
    updateUI();
});
repeatButton.addEventListener('click', () => {
    if (currentIndex >= 0 && currentIndex < words.length) {
        speak(words[currentIndex]);
    }
});
restartButton.addEventListener('click', resetApp);