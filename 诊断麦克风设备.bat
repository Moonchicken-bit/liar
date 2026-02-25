@echo off
chcp 65001 >nul
echo ========================================
echo 麦克风设备诊断工具
echo ========================================
echo.
echo 这个工具会：
echo 1. 列出所有可用的音频输入设备
echo 2. 测试默认麦克风是否工作
echo 3. 显示实时音频能量
echo.
echo 请在测试时对着麦克风说话！
echo.
pause

python 诊断麦克风设备.py

pause
