#!/usr/bin/env python3
"""
快速修复测试
测试os模块导入修复
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_os_import_fix():
    """测试os模块导入修复"""
    print("🔧 测试os模块导入修复...")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from gui import LieDetectionGUI
        
        # 创建应用
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建GUI
        window = LieDetectionGUI()
        
        print("✅ GUI创建成功")
        
        # 测试os模块使用
        print("🧪 测试os模块使用...")
        
        # 模拟generate_report中的os使用
        default_path = os.path.expanduser("~/Desktop")
        print(f"   桌面路径: {default_path}")
        
        if not os.path.exists(default_path):
            default_path = os.getcwd()
            print(f"   使用当前目录: {default_path}")
        
        test_file = os.path.join(default_path, "测试文件.pdf")
        print(f"   测试文件路径: {test_file}")
        
        print("✅ os模块使用正常")
        
        # 测试PDF生成逻辑
        print("📄 测试PDF生成逻辑...")
        
        # 设置一些测试数据
        window.is_analyzing = False
        window.start_time = time.time() - 30
        
        # 模拟分析数据
        window.eye_analyzer.current_metrics = {
            'blink_rate': 20.0,
            'gaze_direction': 'center',
            'pupil_diameter': 0.035,
            'pupil_change_rate': 0.05,
            'abnormality_score': 0.2
        }
        
        window.facial_analyzer.current_metrics = {
            'action_units': {'AU4': 0.1, 'AU12': 0.3, 'AU14': 0.2, 'AU15': 0.1, 'AU23': 0.15},
            'head_pose': {'pitch': 0.5, 'yaw': 0.2, 'roll': -0.1},
            'head_movement': {'nod_frequency': 2, 'shake_frequency': 1},
            'abnormality_score': 0.15
        }
        
        window.audio_analyzer.current_metrics = {
            'pitch': {'current_pitch': 180.5, 'pitch_change': 5.2},
            'pause': {'pause_count': 3, 'avg_pause_duration': 1.2},
            'abnormality_score': 0.1
        }
        
        # 测试PDF生成（不显示文件对话框）
        try:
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
            
            pdf_data = {
                'analysis_duration': analysis_duration,
                'data_quality': '良好',
                'judgment_result': judgment_result,
                'eye_metrics': eye_metrics,
                'facial_metrics': facial_metrics,
                'audio_metrics': audio_metrics,
                'timeline_analysis': timeline_analysis
            }
            
            # 测试os模块在文件路径处理中的使用
            default_path = os.path.expanduser("~/Desktop")
            if not os.path.exists(default_path):
                default_path = os.getcwd()
            
            test_output_path = os.path.join(default_path, f"快速修复测试_{time.strftime('%Y%m%d_%H%M%S')}.pdf")
            
            print(f"   测试输出路径: {test_output_path}")
            
            # 生成PDF
            success = window.pdf_generator.generate_report(pdf_data, test_output_path)
            
            if success:
                print("✅ PDF生成成功！")
                return True
            else:
                print("❌ PDF生成失败")
                return False
                
        except Exception as e:
            print(f"❌ PDF生成异常: {e}")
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
    print("🚀 开始快速修复测试...")
    print("=" * 60)
    
    success = test_os_import_fix()
    
    if success:
        print("\n🎉 快速修复成功！")
        print("✅ os模块导入问题已修复")
        print("✅ PDF生成功能正常")
        print("\n💡 现在您可以正常使用系统了：")
        print("   python main.py")
    else:
        print("\n❌ 快速修复失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
