@echo off
chcp 65001 >nul
echo ========================================
echo 句子检测调试工具 - 详细版
echo ========================================
echo.
echo 这个工具会显示：
echo 1. 每一帧的说话状态
echo 2. 句子分析器的内部状态
echo 3. 为什么句子被检测到或没被检测到
echo.
echo 使用方法：
echo - 对着麦克风说话
echo - 每句话之间停顿 1-2 秒
echo - 观察控制台输出
echo.
pause

python 调试句子检测_详细版.py

pause
