#!/usr/bin/env python3
"""
最终测试修复
测试修复后的GUI PDF生成功能
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_fixed_gui():
    """测试修复后的GUI"""
    print("🧪 测试修复后的GUI...")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from gui import LieDetectionGUI
        
        # 创建应用
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建GUI
        window = LieDetectionGUI()
        
        print("✅ GUI创建成功")
        
        # 模拟用户操作流程
        print("\n📋 模拟用户操作流程:")
        
        # 1. 开始分析
        print("1. 开始分析...")
        window.start_analysis()
        print("   ✅ 开始分析成功")
        
        # 2. 等待几秒钟
        print("2. 等待数据收集...")
        time.sleep(3)
        print("   ✅ 数据收集完成")
        
        # 3. 停止分析
        print("3. 停止分析...")
        window.stop_analysis()
        print("   ✅ 停止分析成功")
        
        # 4. 检查数据状态
        print("4. 检查数据状态...")
        eye_metrics = window.eye_analyzer.get_current_metrics()
        facial_metrics = window.facial_analyzer.get_current_metrics()
        audio_metrics = window.audio_analyzer.get_current_metrics()
        
        print(f"   眼部数据: {len(eye_metrics) if eye_metrics else 0}项")
        print(f"   面部数据: {len(facial_metrics) if facial_metrics else 0}项")
        print(f"   语音数据: {len(audio_metrics) if audio_metrics else 0}项")
        
        # 5. 测试PDF生成（不显示文件对话框）
        print("5. 测试PDF生成逻辑...")
        
        try:
            # 直接调用PDF生成逻辑，跳过文件对话框
            judgment_result = window.judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
            timeline_analysis = window.judgment_model.get_timeline_analysis()
            
            # 计算分析时长
            analysis_duration = "未知"
            if window.start_time:
                duration_seconds = time.time() - window.start_time
                minutes = int(duration_seconds // 60)
                seconds = int(duration_seconds % 60)
                analysis_duration = f"{minutes}分{seconds}秒"
            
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
            
            # 验证数据完整性
            required_keys = ['analysis_duration', 'data_quality', 'judgment_result', 
                           'eye_metrics', 'facial_metrics', 'audio_metrics', 'timeline_analysis']
            
            for key in required_keys:
                if key not in pdf_data:
                    print(f"   ❌ 缺少必要的数据字段: {key}")
                    return False
                if pdf_data[key] is None:
                    print(f"   ❌ 数据字段为空: {key}")
                    return False
            
            print("   ✅ 数据完整性验证通过")
            
            # 测试PDF生成
            output_path = f'最终测试修复_{time.strftime("%Y%m%d_%H%M%S")}.pdf'
            success = window.pdf_generator.generate_report(pdf_data, output_path)
            
            if success:
                print(f"   ✅ PDF生成成功: {output_path}")
                return True
            else:
                print("   ❌ PDF生成失败")
                return False
                
        except Exception as e:
            print(f"   ❌ PDF生成异常: {e}")
            import traceback
            traceback.print_exc()
            return False
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始最终测试修复...")
    print("=" * 60)
    
    success = test_fixed_gui()
    
    if success:
        print("\n🎉 最终测试成功！")
        print("✅ 修复后的GUI工作正常")
        print("💡 现在您可以正常使用PDF生成功能了")
        print("\n📋 使用说明:")
        print("   1. 运行: python main.py")
        print("   2. 点击'开始分析'")
        print("   3. 等待至少30秒")
        print("   4. 点击'停止分析'")
        print("   5. 点击'生成报告'")
        print("   6. 选择保存位置（默认桌面）")
    else:
        print("\n❌ 最终测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
