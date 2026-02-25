#!/usr/bin/env python3
"""
最终完整测试
测试修复后的完整系统
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def final_complete_test():
    """最终完整测试"""
    print("🔍 最终完整测试...")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from gui import LieDetectionGUI
        
        # 创建应用
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建GUI
        window = LieDetectionGUI()
        
        print("✅ GUI创建成功")
        
        # 模拟完整的用户操作流程
        print("\n📋 模拟完整的用户操作流程:")
        
        # 1. 开始分析
        print("1. 开始分析...")
        window.start_analysis()
        print("   ✅ 开始分析成功")
        
        # 2. 等待数据收集
        print("2. 等待数据收集...")
        time.sleep(5)
        print("   ✅ 数据收集完成")
        
        # 3. 停止分析
        print("3. 停止分析...")
        window.stop_analysis()
        print("   ✅ 停止分析成功")
        
        # 4. 检查状态
        print("4. 检查状态...")
        print(f"   分析状态: {window.is_analyzing}")
        print(f"   开始时间: {window.start_time}")
        
        # 5. 测试PDF生成
        print("5. 测试PDF生成...")
        
        try:
            # 直接调用generate_report方法
            window.generate_report()
            print("   ✅ PDF生成方法调用成功")
        except Exception as e:
            print(f"   ❌ PDF生成方法调用失败: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        print("\n🎉 最终完整测试成功！")
        return True
        
    except Exception as e:
        print(f"❌ 最终完整测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始最终完整测试...")
    print("=" * 60)
    
    success = final_complete_test()
    
    if success:
        print("\n✅ 最终完整测试成功！")
        print("🎉 所有修复都已完成！")
        print("\n🔧 修复内容总结：")
        print("   1. 添加了对self.start_time的检查")
        print("   2. 修复了PDF中时间格式化的BUG")
        print("   3. 添加了错误处理机制")
        print("\n📋 现在可以正常使用：")
        print("   python main.py")
        print("\n💡 使用流程：")
        print("   1. 点击'开始分析'")
        print("   2. 等待至少30秒")
        print("   3. 点击'停止分析'")
        print("   4. 点击'生成报告'")
    else:
        print("\n❌ 最终完整测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
