#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import os
import platform
import traceback

def main():
    print("===== 调试信息 =====")
    print(f"Python版本: {sys.version}")
    print(f"操作系统: {platform.platform()}")
    print(f"当前目录: {os.getcwd()}")
    print("\n===== 已安装的模块 =====")
    
    try:
        import pip
        installed_packages = [pkg.key for pkg in pip.get_installed_distributions()]
        print(f"已安装的包: {', '.join(installed_packages)}")
    except:
        print("无法获取已安装的包")
    
    print("\n===== 尝试导入PyQt5 =====")
    try:
        import PyQt5
        print(f"PyQt5已安装: {PyQt5.__version__ if hasattr(PyQt5, '__version__') else '版本未知'}")
    except Exception as e:
        print(f"导入PyQt5失败: {e}")
        print("尝试安装PyQt5...")
        try:
            import subprocess
            subprocess.check_call([sys.executable, "-m", "pip", "install", "PyQt5"])
            print("PyQt5安装完成，请重新运行此脚本")
        except Exception as e:
            print(f"安装PyQt5失败: {e}")
    
    print("\n===== 文件检查 =====")
    files_to_check = [
        "minimal_app.py",
        "simple_desktop_app.py",
        "desktop_app.py"
    ]
    
    for file in files_to_check:
        if os.path.exists(file):
            print(f"{file}: 存在 ({os.path.getsize(file)} 字节)")
        else:
            print(f"{file}: 不存在")
    
    print("\n===== 尝试运行最简应用 =====")
    try:
        if os.path.exists("minimal_app.py"):
            print("找到minimal_app.py，尝试运行...")
            with open("minimal_app.py", "r", encoding="utf-8") as f:
                content = f.read()
                print(f"文件内容 (前100个字符): {content[:100]}...")
            
            # 尝试导入并运行
            try:
                print("尝试导入MinimalApp类...")
                from minimal_app import MinimalApp
                print("成功导入MinimalApp类")
                
                print("尝试导入QApplication...")
                from PyQt5.QtWidgets import QApplication
                print("成功导入QApplication")
                
                print("尝试创建应用实例...")
                app = QApplication(sys.argv)
                print("成功创建应用实例")
                
                print("尝试创建窗口...")
                window = MinimalApp()
                print("成功创建窗口")
                
                print("尝试显示窗口...")
                window.show()
                print("成功显示窗口")
                
                print("尝试进入事件循环...")
                sys.exit(app.exec_())
            except Exception as e:
                print(f"运行应用时出错: {e}")
                print("详细错误信息:")
                traceback.print_exc()
        else:
            print("找不到minimal_app.py文件")
    except Exception as e:
        print(f"尝试运行应用时出错: {e}")
        traceback.print_exc()
    
    input("\n按Enter键退出...")

if __name__ == "__main__":
    main()
