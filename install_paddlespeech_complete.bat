@echo off
chcp 65001 >nul
echo ========================================
echo 完整安装 PaddleSpeech 及所有依赖
echo ========================================
echo.
echo 此脚本会安装所有必需的依赖包
echo 预计需要 15-20 分钟
echo.
pause

echo.
echo [1/4] 安装核心依赖...
echo.
pip install --default-timeout=300 -i https://pypi.tuna.tsinghua.edu.cn/simple braceexpand editdistance g2p_en g2pm h5py hyperpyyaml inflect jsonlines loguru nara-wpe opencc-python-reimplemented paddleaudio paddlenlp paddlespeech-feat-ure pattern-singleton praatio timer typeguard visualdl yacs kaldiio librosa soundfile onnxruntime==1.16.0

if errorlevel 1 (
    echo.
    echo 清华镜像失败，尝试阿里云镜像...
    pip install --default-timeout=300 -i https://mirrors.aliyun.com/pypi/simple/ braceexpand editdistance g2p_en g2pm h5py hyperpyyaml inflect jsonlines loguru nara-wpe opencc-python-reimplemented paddleaudio paddlenlp paddlespeech-feat-ure pattern-singleton praatio timer typeguard visualdl yacs kaldiio librosa soundfile onnxruntime==1.16.0
)

if errorlevel 1 (
    echo.
    echo 阿里云镜像失败，尝试百度镜像...
    pip install --default-timeout=300 -i https://mirror.baidu.com/pypi/simple braceexpand editdistance g2p_en g2pm h5py hyperpyyaml inflect jsonlines loguru nara-wpe opencc-python-reimplemented paddleaudio paddlenlp paddlespeech-feat-ure pattern-singleton praatio timer typeguard visualdl yacs kaldiio librosa soundfile onnxruntime==1.16.0
)

echo.
echo [2/4] 检查依赖安装情况...
python -c "import braceexpand, editdistance, h5py, inflect, librosa; print('✅ 核心依赖安装成功')" 2>nul
if errorlevel 1 (
    echo ⚠️ 部分依赖可能未安装成功，但继续尝试...
)

echo.
echo [3/4] 安装 PaddleSpeech...
echo.
pip install --default-timeout=300 -i https://pypi.tuna.tsinghua.edu.cn/simple paddlespeech==1.4.1

if errorlevel 1 (
    echo.
    echo 清华镜像失败，尝试百度镜像...
    pip install --default-timeout=300 -i https://mirror.baidu.com/pypi/simple paddlespeech==1.4.1
)

if errorlevel 1 (
    echo.
    echo 百度镜像失败，尝试阿里云镜像...
    pip install --default-timeout=300 -i https://mirrors.aliyun.com/pypi/simple/ paddlespeech==1.4.1
)

if errorlevel 1 (
    echo.
    echo 所有镜像都失败，尝试官方源...
    pip install --default-timeout=300 paddlespeech==1.4.1
)

echo.
echo [4/4] 验证安装...
python -c "from paddlespeech.cli.asr.infer import ASRExecutor; print('✅ PaddleSpeech 安装成功！')" 2>nul
if errorlevel 1 (
    echo.
    echo ========================================
    echo ⚠️ 验证失败
    echo ========================================
    echo.
    echo 可能的原因：
    echo 1. 网络连接不稳定
    echo 2. 某些依赖包安装失败
    echo 3. 版本冲突
    echo.
    echo 建议操作：
    echo 1. 查看上面的错误信息
    echo 2. 运行：pip list ^| findstr paddle
    echo 3. 查看：离线安装指南.md
    echo 4. 或者暂时不使用语音识别，直接运行 run.bat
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

echo.
echo 查看已安装的 Paddle 相关包：
pip list | findstr paddle

echo.
pause
