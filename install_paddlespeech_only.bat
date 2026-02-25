@echo off
chcp 65001 >nul
echo ========================================
echo 安装 PaddleSpeech（简化版）
echo ========================================
echo.
echo PaddlePaddle 已安装，只需安装 PaddleSpeech
echo 预计需要 10-15 分钟
echo.
pause

echo.
echo [1/3] 安装基础依赖...
echo.
echo 安装 onnxruntime...
pip install onnxruntime==1.16.0 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300
if errorlevel 1 (
    echo 尝试阿里云镜像...
    pip install onnxruntime==1.16.0 -i https://mirrors.aliyun.com/pypi/simple/ --default-timeout=300
)

echo.
echo 安装音频处理库...
pip install librosa soundfile -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300

echo.
echo [2/3] 安装 PaddleSpeech 依赖...
pip install kaldiio praatio yacs -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300

echo.
echo [3/3] 安装 PaddleSpeech...
echo.
echo 尝试清华镜像...
pip install --no-deps paddlespeech==1.4.1 -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300
if errorlevel 1 (
    echo.
    echo 尝试百度镜像...
    pip install --no-deps paddlespeech==1.4.1 -i https://mirror.baidu.com/pypi/simple --default-timeout=300
)
if errorlevel 1 (
    echo.
    echo 尝试阿里云镜像...
    pip install --no-deps paddlespeech==1.4.1 -i https://mirrors.aliyun.com/pypi/simple/ --default-timeout=300
)
if errorlevel 1 (
    echo.
    echo 尝试中科大镜像...
    pip install --no-deps paddlespeech==1.4.1 -i https://pypi.mirrors.ustc.edu.cn/simple/ --default-timeout=300
)
if errorlevel 1 (
    echo.
    echo 尝试豆瓣镜像...
    pip install --no-deps paddlespeech==1.4.1 -i https://pypi.douban.com/simple/ --default-timeout=300
)

echo.
echo [验证] 测试 PaddleSpeech...
python -c "from paddlespeech.cli.asr.infer import ASRExecutor; print('✅ PaddleSpeech 安装成功！')" 2>nul
if errorlevel 1 (
    echo.
    echo ========================================
    echo ⚠️ 安装可能未完全成功
    echo ========================================
    echo.
    echo 请检查错误信息，或查看：离线安装指南.md
    echo.
    echo 如果网络问题持续，可以：
    echo 1. 暂时不使用语音识别功能
    echo 2. 直接运行 run.bat（其他功能完全正常）
    echo 3. 等网络稳定后再重试
    echo.
) else (
    echo.
    echo ========================================
    echo ✅ 安装完成！
    echo ========================================
    echo.
    echo 首次使用时会自动下载模型（约500MB）
    echo 现在可以运行 run.bat 启动系统
    echo.
)

pause
