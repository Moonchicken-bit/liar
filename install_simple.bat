@echo off
echo ========================================
echo 简化安装 - 仅安装必需组件
echo ========================================

echo.
echo [1/3] 安装音频处理库...
pip install soundfile librosa

echo.
echo [2/3] 安装语音识别库（在线方案）...
pip install SpeechRecognition

echo.
echo [3/3] 尝试安装PyAudio（如果失败可跳过）...
pip install pyaudio
if errorlevel 1 (
    echo.
    echo PyAudio安装失败，这是正常的
    echo 系统会使用备用录音方案
    echo.
)

echo.
echo ========================================
echo 安装完成！
echo ========================================
echo.
echo 系统将使用Google语音识别（需要网络）
echo 如果需要离线识别，请手动安装PaddleSpeech
echo.
pause
