@echo off
chcp 65001 >nul
echo ========================================
echo PaddleSpeech 安装脚本 (重试版)
echo ========================================
echo.
echo 此脚本会尝试多个镜像源，直到成功
echo 预计需要 20-30 分钟
echo.
pause

echo.
echo [步骤 1/5] 检查 Python 环境...
python --version
if errorlevel 1 (
    echo 错误：未找到 Python
    pause
    exit /b 1
)

echo.
echo [步骤 2/5] 安装 PaddlePaddle...
python -c "import paddle" 2>nul
if errorlevel 1 (
    echo 正在安装 PaddlePaddle...
    pip install paddlepaddle==3.0.0b1 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300
    if errorlevel 1 (
        echo 尝试备用镜像...
        pip install paddlepaddle==3.0.0b1 -i https://mirror.baidu.com/pypi/simple --default-timeout=300
    )
) else (
    echo PaddlePaddle 已安装
)

echo.
echo [步骤 3/5] 安装基础依赖...
echo 安装 onnxruntime (这可能需要几分钟)...
pip install onnxruntime==1.16.0 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300
if errorlevel 1 (
    pip install onnxruntime==1.16.0 -i https://mirrors.aliyun.com/pypi/simple/ --default-timeout=300
)

echo 安装音频处理库...
pip install librosa soundfile -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300

echo.
echo [步骤 4/5] 安装 PaddleSpeech 依赖...
pip install kaldiio praatio yacs -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300

echo.
echo [步骤 5/5] 安装 PaddleSpeech...
echo 尝试清华镜像...
pip install --no-deps paddlespeech==1.4.1 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300
if errorlevel 1 (
    echo 尝试百度镜像...
    pip install --no-deps paddlespeech==1.4.1 -i https://mirror.baidu.com/pypi/simple --default-timeout=300
)
if errorlevel 1 (
    echo 尝试阿里云镜像...
    pip install --no-deps paddlespeech==1.4.1 -i https://mirrors.aliyun.com/pypi/simple/ --default-timeout=300
)
if errorlevel 1 (
    echo 尝试官方源...
    pip install --no-deps paddlespeech==1.4.1 --default-timeout=300
)

echo.
echo [验证安装] 测试 PaddleSpeech...
python -c "from paddlespeech.cli.asr.infer import ASRExecutor; print('PaddleSpeech 导入成功')" 2>nul
if errorlevel 1 (
    echo.
    echo ========================================
    echo 安装可能未完全成功
    echo ========================================
    echo.
    echo 请尝试以下操作：
    echo 1. 检查网络连接
    echo 2. 手动运行：pip list ^| findstr paddle
    echo 3. 查看是否有 paddlespeech 和 paddlepaddle
    echo.
) else (
    echo.
    echo ========================================
    echo 安装成功！
    echo ========================================
    echo.
    echo 首次使用时会自动下载模型（约500MB）
    echo 现在可以运行 run.bat 启动系统
    echo.
)

pause
