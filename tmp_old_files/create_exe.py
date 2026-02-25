"""
此脚本用于创建独立的可执行文件
需要先安装PyInstaller: pip install pyinstaller
"""

import os
import sys
import subprocess

# 创建一个简单的GUI应用程序
with open("standalone_app.py", "w", encoding="utf-8") as f:
    f.write("""
import tkinter as tk
from tkinter import messagebox

def main():
    # 创建主窗口
    root = tk.Tk()
    root.title("AI撒谎研判系统 - 独立版")
    root.geometry("500x300")
    root.configure(bg="#0a0a14")  # 深色背景
    
    # 添加标题
    title_label = tk.Label(root, text="AI撒谎研判系统", 
                          font=("Arial", 20, "bold"),
                          fg="#00f0ff",  # 霓虹蓝色
                          bg="#0a0a14")
    title_label.pack(pady=20)
    
    # 添加状态标签
    status_label = tk.Label(root, text="系统就绪", 
                           font=("Arial", 12),
                           fg="#e0e0ff",
                           bg="#0a0a14")
    status_label.pack(pady=10)
    
    # 添加功能按钮
    def start_analysis():
        status_label.config(text="分析系统启动中...")
        messagebox.showinfo("系统消息", "此版本仅用于测试！完整功能需要安装Python环境。")
        status_label.config(text="测试完成")
    
    start_button = tk.Button(root, text="启动分析", 
                            command=start_analysis,
                            width=20, height=2,
                            bg="#1a1a2e",
                            fg="#00f0ff",
                            activebackground="#2a2a4e")
    start_button.pack(pady=20)
    
    # 添加退出按钮
    exit_button = tk.Button(root, text="退出", 
                           command=root.destroy,
                           width=20,
                           bg="#1a1a2e",
                           fg="#e0e0ff",
                           activebackground="#2a2a4e")
    exit_button.pack(pady=10)
    
    # 启动主循环
    root.mainloop()

if __name__ == "__main__":
    main()
""")

# 创建批处理文件来生成可执行文件
with open("build_exe.bat", "w") as f:
    f.write("""@echo off
echo 正在安装PyInstaller...
pip install pyinstaller

echo 正在创建可执行文件...
pyinstaller --onefile --windowed standalone_app.py

echo 完成！
echo 可执行文件位于dist文件夹中
pause
""")

print("已创建create_exe.py和build_exe.bat")
print("请运行build_exe.bat来创建独立的可执行文件")

