#!/usr/bin/env python3
"""
测试暂停后保存
测试暂停分析后保存PDF报告的功能
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_stop_save_workflow():
    """测试暂停后保存工作流程"""
    print("🧪 测试暂停后保存工作流程...")
    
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
        print("2. 等待数据收集 (5秒)...")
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
        
        # 5. 检查判断模型状态
        print("5. 检查判断模型状态...")
        judgment = window.judgment_model.get_current_judgment()
        if judgment:
            print("   ✅ 判断模型有当前结果")
            print(f"   判断结果: {judgment['judgment_label']}")
            print(f"   可信度: {judgment['credibility_score']:.2f}")
        else:
            print("   ❌ 判断模型没有当前结果")
            return False
        
        # 6. 测试PDF生成
        print("6. 测试PDF生成...")
        
        # 创建测试目录
        test_dir = os.path.join(os.getcwd(), 'test_stop_save')
        os.makedirs(test_dir, exist_ok=True)
        test_file = os.path.join(test_dir, f'暂停后保存测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
        
        # 获取当前分析数据
        eye_metrics = window.eye_analyzer.get_current_metrics()
        facial_metrics = window.facial_analyzer.get_current_metrics()
        audio_metrics = window.audio_analyzer.get_current_metrics()
        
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
            'data_quality': '良好',
            'judgment_result': judgment,
            'eye_metrics': eye_metrics,
            'facial_metrics': facial_metrics,
            'audio_metrics': audio_metrics,
            'timeline_analysis': window.judgment_model.get_timeline_analysis()
        }
        
        # 生成PDF
        print(f"   📄 生成PDF: {test_file}")
        success = window.pdf_generator.generate_report(pdf_data, test_file)
        
        if success and os.path.exists(test_file):
            file_size = os.path.getsize(test_file)
            print(f"   ✅ PDF生成成功: {test_file} (大小: {file_size} 字节)")
        else:
            print(f"   ❌ PDF生成失败")
            if not os.path.exists(test_file):
                print(f"   ❌ 文件未创建: {test_file}")
            return False
        
        # 7. 测试直接调用generate_report方法
        print("7. 测试直接调用generate_report方法...")
        window.generate_report()
        print("   ✅ generate_report方法调用成功")
        
        # 8. 清理测试文件
        try:
            os.remove(test_file)
            os.rmdir(test_dir)
            print("   ✅ 测试文件清理成功")
        except Exception as e:
            print(f"   ⚠️ 清理文件失败: {e}")
        
        print("\n🎉 测试成功！")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始测试暂停后保存...")
    print("=" * 60)
    
    success = test_stop_save_workflow()
    
    if success:
        print("\n✅ 测试成功！")
        print("🎉 暂停后保存功能已修复！")
        print("\n🔧 修复内容总结：")
        print("   1. 在stop_analysis方法中添加最终判断模型更新")
        print("   2. 添加get_current_judgment方法获取当前判断结果")
        print("   3. 修改generate_report方法，优先使用已有判断结果")
        print("   4. 保存当前判断结果到current_judgment属性")
        print("\n💡 现在可以正常使用：")
        print("   1. 开始分析")
        print("   2. 停止分析")
        print("   3. 生成报告（无需重置）")
    else:
        print("\n❌ 测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
