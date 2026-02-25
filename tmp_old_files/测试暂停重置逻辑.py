#!/usr/bin/env python3
"""
测试暂停重置逻辑
测试暂停后可以保存，重置后不能保存的逻辑
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_stop_reset_logic():
    """测试暂停重置逻辑"""
    print("🧪 测试暂停重置逻辑...")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from gui import LieDetectionGUI
        
        # 创建应用
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建GUI
        window = LieDetectionGUI()
        
        print("✅ GUI创建成功")
        
        # 测试场景1：暂停后保存
        print("\n📋 测试场景1: 暂停后保存")
        
        # 1. 开始分析
        print("1. 开始分析...")
        window.start_analysis()
        print("   ✅ 开始分析成功")
        print(f"   开始时间: {window.start_time}")
        
        # 2. 等待数据收集
        print("2. 等待数据收集 (3秒)...")
        time.sleep(3)
        print("   ✅ 数据收集完成")
        
        # 3. 停止分析
        print("3. 停止分析...")
        window.stop_analysis()
        print("   ✅ 停止分析成功")
        print(f"   分析状态: {window.is_analyzing}")
        print(f"   开始时间: {window.start_time}")
        
        # 4. 检查是否可以生成报告
        print("4. 检查是否可以生成报告...")
        can_generate = window.start_time is not None
        print(f"   可以生成报告: {can_generate}")
        
        if not can_generate:
            print("   ❌ 测试失败: 暂停后应该可以生成报告")
            return False
        
        # 测试场景2：重置后不能保存
        print("\n📋 测试场景2: 重置后不能保存")
        
        # 5. 重置系统
        print("5. 重置系统...")
        window.reset_system()
        print("   ✅ 重置系统成功")
        
        # 6. 检查是否可以生成报告
        print("6. 检查是否可以生成报告...")
        can_generate = window.start_time is not None
        print(f"   可以生成报告: {can_generate}")
        
        if can_generate:
            print("   ❌ 测试失败: 重置后不应该可以生成报告")
            return False
        
        # 测试场景3：再次分析后可以保存
        print("\n📋 测试场景3: 再次分析后可以保存")
        
        # 7. 再次开始分析
        print("7. 再次开始分析...")
        window.start_analysis()
        print("   ✅ 再次开始分析成功")
        print(f"   开始时间: {window.start_time}")
        
        # 8. 等待数据收集
        print("8. 等待数据收集 (3秒)...")
        time.sleep(3)
        print("   ✅ 数据收集完成")
        
        # 9. 停止分析
        print("9. 停止分析...")
        window.stop_analysis()
        print("   ✅ 停止分析成功")
        
        # 10. 检查是否可以生成报告
        print("10. 检查是否可以生成报告...")
        can_generate = window.start_time is not None
        print(f"    可以生成报告: {can_generate}")
        
        if not can_generate:
            print("    ❌ 测试失败: 再次分析后应该可以生成报告")
            return False
        
        print("\n🎉 测试成功！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始测试暂停重置逻辑...")
    print("=" * 60)
    
    success = test_stop_reset_logic()
    
    if success:
        print("\n✅ 测试成功！")
        print("🎉 暂停重置逻辑已修复！")
        print("\n🔧 修复内容总结：")
        print("   1. 暂停分析后保留start_time，可以生成报告")
        print("   2. 重置系统时将start_time设为None，不能生成报告")
        print("   3. 再次分析后重新设置start_time，可以生成报告")
        print("\n💡 现在可以正常使用：")
        print("   1. 开始分析")
        print("   2. 停止分析")
        print("   3. 生成报告（成功）")
        print("   4. 重置系统")
        print("   5. 尝试生成报告（失败，符合预期）")
    else:
        print("\n❌ 测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
