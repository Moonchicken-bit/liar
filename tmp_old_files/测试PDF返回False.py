#!/usr/bin/env python3
"""
测试PDF返回False的情况
模拟PDF生成器返回False的场景
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_pdf_false_scenarios():
    """测试PDF返回False的场景"""
    print("🧪 测试PDF返回False的场景...")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from gui import LieDetectionGUI
        
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        window = LieDetectionGUI()
        
        # 设置一些数据
        window.is_analyzing = False
        window.start_time = time.time() - 30
        
        # 模拟数据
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
        
        print("✅ 数据设置完成")
        
        # 测试1: 模拟文件路径为空的情况
        print("\n测试1: 模拟文件路径为空")
        
        # 临时修改PDF生成器，让它返回False
        original_generate_report = window.pdf_generator.generate_report
        
        def mock_generate_report_false(data, output_path):
            print(f"[模拟] PDF生成器返回False，路径: {output_path}")
            return False
        
        window.pdf_generator.generate_report = mock_generate_report_false
        
        # 模拟文件对话框返回有效路径
        print("   模拟文件对话框返回有效路径...")
        
        # 手动调用generate_report方法的关键部分
        try:
            eye_metrics = window.eye_analyzer.get_current_metrics()
            facial_metrics = window.facial_analyzer.get_current_metrics()
            audio_metrics = window.audio_analyzer.get_current_metrics()
            judgment_result = window.judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
            timeline_analysis = window.judgment_model.get_timeline_analysis()
            
            pdf_data = {
                'analysis_duration': '30秒',
                'data_quality': '良好',
                'judgment_result': judgment_result,
                'eye_metrics': eye_metrics,
                'facial_metrics': facial_metrics,
                'audio_metrics': audio_metrics,
                'timeline_analysis': timeline_analysis
            }
            
            # 模拟文件路径
            file_path = "test_output.pdf"
            
            print(f"   调用PDF生成器: {file_path}")
            success = window.pdf_generator.generate_report(pdf_data, file_path)
            
            if success:
                print("   ✅ PDF生成成功")
            else:
                print("   ❌ PDF生成失败 - 这应该会触发错误消息")
                
        except Exception as e:
            print(f"   ❌ 测试失败: {e}")
            import traceback
            traceback.print_exc()
        
        # 恢复原始方法
        window.pdf_generator.generate_report = original_generate_report
        
        # 测试2: 检查PDF生成器在什么情况下会返回False
        print("\n测试2: 检查PDF生成器返回False的情况")
        
        # 测试无效数据
        invalid_data = None
        try:
            success = window.pdf_generator.generate_report(invalid_data, "test.pdf")
            print(f"   无效数据测试: {success}")
        except Exception as e:
            print(f"   无效数据测试异常: {e}")
        
        # 测试空数据
        empty_data = {}
        try:
            success = window.pdf_generator.generate_report(empty_data, "test.pdf")
            print(f"   空数据测试: {success}")
        except Exception as e:
            print(f"   空数据测试异常: {e}")
        
        # 测试无效文件路径
        valid_data = {
            'analysis_duration': '30秒',
            'data_quality': '良好',
            'judgment_result': {'credibility_score': 0.75},
            'eye_metrics': {},
            'facial_metrics': {},
            'audio_metrics': {},
            'timeline_analysis': {}
        }
        
        try:
            # 测试无效路径
            success = window.pdf_generator.generate_report(valid_data, "/invalid/path/test.pdf")
            print(f"   无效路径测试: {success}")
        except Exception as e:
            print(f"   无效路径测试异常: {e}")
        
        # 测试只读路径
        try:
            success = window.pdf_generator.generate_report(valid_data, "C:/Windows/test.pdf")
            print(f"   只读路径测试: {success}")
        except Exception as e:
            print(f"   只读路径测试异常: {e}")
        
        print("\n✅ 测试完成")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始测试PDF返回False的情况...")
    print("=" * 60)
    
    success = test_pdf_false_scenarios()
    
    if success:
        print("\n🎉 测试完成！")
        print("💡 如果PDF生成器返回False，会显示错误消息")
        print("💡 如果用户取消文件保存，不会显示错误消息")
    else:
        print("\n❌ 测试失败！")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
