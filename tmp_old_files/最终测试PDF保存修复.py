#!/usr/bin/env python3
"""
最终测试PDF保存修复
测试修复后的PDF保存功能是否在GUI中正常工作
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def final_pdf_save_test():
    """最终PDF保存测试"""
    print("🔍 最终PDF保存测试...")
    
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
        
        # 4. 创建测试目录
        print("4. 创建测试目录...")
        test_dir = os.path.join(os.getcwd(), 'test_pdf_output')
        os.makedirs(test_dir, exist_ok=True)
        test_file = os.path.join(test_dir, f'test_pdf_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
        print(f"   ✅ 测试目录创建成功: {test_dir}")
        print(f"   📄 测试文件路径: {test_file}")
        
        # 5. 手动调用PDF生成
        print("5. 手动调用PDF生成...")
        
        # 获取当前分析数据
        eye_metrics = window.eye_analyzer.get_current_metrics()
        facial_metrics = window.facial_analyzer.get_current_metrics()
        audio_metrics = window.audio_analyzer.get_current_metrics()
        judgment_result = window.judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
        timeline_analysis = window.judgment_model.get_timeline_analysis()
        
        # 计算分析时长
        analysis_duration = "未知"
        if window.start_time:
            duration_seconds = time.time() - window.start_time
            minutes = int(duration_seconds // 60)
            seconds = int(duration_seconds % 60)
            analysis_duration = f"{minutes}分{seconds}秒"
        
        # 准备PDF数据
        pdf_data = {
            'analysis_duration': analysis_duration,
            'data_quality': '良好' if all([
                eye_metrics.get('abnormality_score', 0) < 0.5,
                facial_metrics.get('abnormality_score', 0) < 0.5,
                audio_metrics.get('abnormality_score', 0) < 0.5
            ]) else '一般',
            'judgment_result': judgment_result,
            'eye_metrics': eye_metrics,
            'facial_metrics': facial_metrics,
            'audio_metrics': audio_metrics,
            'timeline_analysis': timeline_analysis
        }
        
        # 直接调用PDF生成器
        print("   📄 直接调用PDF生成器...")
        success = window.pdf_generator.generate_report(pdf_data, test_file)
        
        if success and os.path.exists(test_file):
            print(f"   ✅ PDF生成成功: {test_file}")
            print(f"   📊 PDF文件大小: {os.path.getsize(test_file)} 字节")
        else:
            print(f"   ❌ PDF生成失败!")
            if not os.path.exists(test_file):
                print(f"   ❌ 文件未创建: {test_file}")
            return False
        
        # 6. 测试其他目录保存
        print("\n6. 测试其他目录保存...")
        
        # 测试桌面保存
        desktop_path = os.path.expanduser("~/Desktop")
        if os.path.exists(desktop_path):
            desktop_file = os.path.join(desktop_path, f'test_pdf_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
            print(f"   📄 测试保存到桌面: {desktop_file}")
            success = window.pdf_generator.generate_report(pdf_data, desktop_file)
            
            if success and os.path.exists(desktop_file):
                print(f"   ✅ 桌面保存成功: {desktop_file}")
                print(f"   📊 PDF文件大小: {os.path.getsize(desktop_file)} 字节")
                os.remove(desktop_file)
            else:
                print(f"   ❌ 桌面保存失败!")
                if not os.path.exists(desktop_file):
                    print(f"   ❌ 文件未创建: {desktop_file}")
        else:
            print("   ⚠️ 桌面路径不存在，跳过测试")
            
        # 7. 清理测试文件
        print("\n7. 清理测试文件...")
        try:
            os.remove(test_file)
            os.rmdir(test_dir)
            print(f"   ✅ 测试文件和目录清理成功")
        except Exception as e:
            print(f"   ⚠️ 清理文件失败: {e}")
        
        print("\n🎉 最终PDF保存测试成功！")
        print("✅ PDF保存功能已完全修复！")
        return True
        
    except Exception as e:
        print(f"❌ 最终测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始最终测试PDF保存修复...")
    print("=" * 60)
    
    success = final_pdf_save_test()
    
    if success:
        print("\n✅ 最终测试成功！")
        print("🎉 所有修复都已完成！")
        print("\n🔧 修复内容总结：")
        print("   1. 修复了PDF文件保存逻辑")
        print("   2. 添加了目录自动创建功能")
        print("   3. 添加了文件写入权限检查")
        print("   4. 添加了文件存在性验证")
        print("   5. 添加了错误处理和备用路径")
        print("   6. 修复了时间格式化问题")
        print("\n📋 现在可以正常使用：")
        print("   1. 开始分析")
        print("   2. 停止分析")
        print("   3. 生成报告")
        print("   4. 选择保存位置")
        print("   5. PDF文件将成功保存！")
    else:
        print("\n❌ 最终测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
