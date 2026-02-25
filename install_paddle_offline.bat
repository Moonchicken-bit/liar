@echo off
echo ========================================
echo Install PaddleSpeech Offline ASR
echo ========================================

echo.
echo This will install offline speech recognition
echo Installation takes 20-30 minutes, please wait
echo.
pause

echo.
echo [1/4] Checking PaddlePaddle...
python -c "import paddle; print('PaddlePaddle version:', paddle.__version__)" 2>nul
if errorlevel 1 (
    echo Installing PaddlePaddle...
    pip install paddlepaddle==3.0.0b1 -i https://mirror.baidu.com/pypi/simple
) else (
    echo PaddlePaddle already installed
)

echo.
echo [2/4] Installing dependencies (using China mirror)...
echo This step installs onnxruntime and other dependencies, may take 10 minutes
pip install --default-timeout=300 onnxruntime==1.16.0 -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo Trying alternative mirror...
    pip install --default-timeout=300 onnxruntime==1.16.0 -i https://mirrors.aliyun.com/pypi/simple/
)
pip install --default-timeout=300 librosa soundfile -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [3/4] Installing PaddleSpeech...
echo Trying multiple mirrors for best connection...
pip install --default-timeout=300 --no-deps paddlespeech==1.4.1 -i https://pypi.tuna.tsinghua.edu.cn/simple
if errorlevel 1 (
    echo Trying Baidu mirror...
    pip install --default-timeout=300 --no-deps paddlespeech==1.4.1 -i https://mirror.baidu.com/pypi/simple
)
if errorlevel 1 (
    echo Trying Aliyun mirror...
    pip install --default-timeout=300 --no-deps paddlespeech==1.4.1 -i https://mirrors.aliyun.com/pypi/simple/
)

echo.
echo Installing PaddleSpeech dependencies separately...
pip install --default-timeout=300 kaldiio praatio yacs visualdl -i https://pypi.tuna.tsinghua.edu.cn/simple

echo.
echo [4/4] Downloading ASR model (first time use)...
echo This step downloads about 500MB model files, please wait
python -c "from paddlespeech.cli.asr.infer import ASRExecutor; asr = ASRExecutor(); print('Model download complete')"

echo.
echo ========================================
echo Installation Complete!
echo ========================================
echo.
echo You can now use offline speech recognition
echo Run run.bat to start the system
echo.
pause
