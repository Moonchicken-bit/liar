@echo off
chcp 65001 >nul
echo ========================================
echo 测试句子检测逻辑
echo ========================================
echo.
echo 这个测试不使用真实音频
echo 只测试状态机逻辑是否正确
echo.
pause

python 测试句子逻辑.py

pause
