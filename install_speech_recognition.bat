@echo off
echo ========================================
echo 安装语音识别和音频处理依赖
echo ========================================

echo.
echo [1/5] 安装音频处理基础库...
pip install soundfile librosa -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [2/5] 安装PyAudio（音频录制）...
echo 注意：如果PyAudio安装失败，请手动下载whl文件
echo 下载地址：https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
pip install pyaudio -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [3/5] 安装SpeechRecognition（备用方案）...
pip install SpeechRecognition -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [4/5] 尝试安装PaddleSpeech（可选，如果失败将使用备用方案）...
pip install paddlepaddle -i https://mirror.baidu.com/pypi/simple
pip install paddlespeech -i https://mirror.baidu.com/pypi/simple

echo.
echo [5/5] 测试安装...
python -c "import soundfile; import librosa; print('音频处理库安装成功')"

echo.
echo ========================================
echo 安装完成！
echo ========================================
echo.
echo 如果PaddleSpeech安装失败，系统会自动使用备用方案
echo 备用方案使用Google语音识别（需要网络）
echo.
pause
