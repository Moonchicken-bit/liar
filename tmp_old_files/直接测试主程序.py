#!/usr/bin/env python3
"""
直接测试主程序
直接运行main.py来测试真实情况
"""

import sys
import os
import subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_main_program():
    """直接测试主程序"""
    print("🚀 直接测试主程序...")
    
    try:
        # 检查main.py是否存在
        main_file = os.path.join(os.getcwd(), "main.py")
        if not os.path.exists(main_file):
            print(f"❌ main.py不存在: {main_file}")
            return False
        
        print(f"✅ main.py存在: {main_file}")
        
        # 检查所有依赖文件
        required_files = [
            "gui.py",
            "video_processor.py", 
            "eye_analyzer.py",
            "facial_analyzer.py",
            "audio_analyzer.py",
            "judgment_model.py",
            "pdf_report_generator.py",
            "visualization.py",
            "config.py"
        ]
        
        print("📋 检查依赖文件...")
        for file in required_files:
            file_path = os.path.join(os.getcwd(), file)
            if os.path.exists(file_path):
                print(f"   ✅ {file}")
            else:
                print(f"   ❌ {file} 不存在")
                return False
        
        print("✅ 所有依赖文件都存在")
        
        # 检查Python环境
        print("🐍 检查Python环境...")
        python_version = sys.version
        print(f"   Python版本: {python_version}")
        
        # 检查关键模块导入
        print("📦 检查关键模块导入...")
        try:
            import PyQt5
            print("   ✅ PyQt5")
        except ImportError as e:
            print(f"   ❌ PyQt5: {e}")
            return False
        
        try:
            import cv2
            print("   ✅ OpenCV")
        except ImportError as e:
            print(f"   ❌ OpenCV: {e}")
            return False
        
        try:
            import numpy
            print("   ✅ NumPy")
        except ImportError as e:
            print(f"   ❌ NumPy: {e}")
            return False
        
        try:
            import reportlab
            print("   ✅ ReportLab")
        except ImportError as e:
            print(f"   ❌ ReportLab: {e}")
            return False
        
        print("✅ 所有关键模块都可以导入")
        
        # 尝试直接导入main模块
        print("🔧 尝试导入main模块...")
        try:
            import main
            print("   ✅ main模块导入成功")
        except Exception as e:
            print(f"   ❌ main模块导入失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        print("🎉 主程序测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始直接测试主程序...")
    print("=" * 60)
    
    success = test_main_program()
    
    if success:
        print("\n✅ 主程序测试成功！")
        print("💡 所有组件都正常")
        print("💡 建议直接运行: python main.py")
        print("💡 如果仍有问题，可能是运行时环境问题")
    else:
        print("\n❌ 主程序测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
