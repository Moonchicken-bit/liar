@echo off
chcp 65001 >nul
REM 切换到RealSense摄像头
echo ========================================
echo 切换到RealSense摄像头
echo ========================================
echo.

REM 使用Python脚本修改config.py（避免编码问题）
python -c "with open('config.py', 'r', encoding='utf-8') as f: content = f.read(); content = content.replace(\"CAMERA_TYPE = 'default'\", \"CAMERA_TYPE = 'realsense'\"); f2 = open('config.py', 'w', encoding='utf-8'); f2.write(content); f2.close(); print('已切换到RealSense摄像头')"

echo.
echo 请重新启动程序（运行run.bat）以使更改生效。
echo.
pause
