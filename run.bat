@echo off
REM "AI心鉴"心理情绪感知与陈述可信度研判系统 - Windows启动脚本
echo ========================================
echo "AI心鉴"心理情绪感知与陈述可信度研判系统
echo ========================================
echo.
echo 正在启动系统...
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误：未检测到Python安装！
    echo 请先安装Python 3.8或更高版本。
    pause
    exit /b 1
)

REM 运行主程序
python main.py

if errorlevel 1 (
    echo.
    echo 程序运行出错！
    echo 请检查是否已安装所有依赖包：
    echo pip install -r requirements.txt
    pause
)
