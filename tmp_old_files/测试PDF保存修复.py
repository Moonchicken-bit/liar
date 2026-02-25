#!/usr/bin/env python3
"""
测试PDF保存修复
测试PDF保存功能的修复
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_pdf_save_fix():
    """测试PDF保存修复"""
    print("🧪 测试PDF保存修复...")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from pdf_report_generator import PDFReportGenerator
        import tempfile
        
        print("📄 测试PDF直接保存到指定路径...")
        
        # 创建测试数据
        test_data = {
            'analysis_duration': '5分30秒',
            'data_quality': '良好',
            'judgment_result': {
                'credibility_score': 0.75,
                'judgment_label': '中度可信',
                'confidence': 0.8,
                'judgment_description': '根据分析，该对象陈述内容中度可信',
                'modality_scores': {'eye': 0.7, 'facial': 0.8, 'audio': 0.75}
            },
            'eye_metrics': {
                'blink_rate': 22.5,
                'gaze_direction': 'center',
                'pupil_diameter': 0.033,
                'pupil_change_rate': 0.15,
                'abnormality_score': 0.25
            },
            'facial_metrics': {
                'action_units': {'AU4': 0.2, 'AU12': 0.5, 'AU14': 0.1, 'AU15': 0.3, 'AU23': 0.15},
                'head_pose': {'pitch': 1.5, 'yaw': -0.8, 'roll': 0.5},
                'head_movement': {'nod_frequency': 3, 'shake_frequency': 1},
                'abnormality_score': 0.2
            },
            'audio_metrics': {
                'pitch': {'current_pitch': 180.5, 'pitch_change': 15.3},
                'pause': {'pause_count': 5, 'avg_pause_duration': 1.8},
                'abnormality_score': 0.18
            },
            'timeline_analysis': {
                'suspicious_periods': [
                    {
                        'start_time': time.time() - 30,
                        'end_time': time.time() - 25,
                        'duration': 5.0,
                        'severity': '轻微可疑',
                        'credibility': 0.65,
                        'eye_abnormality': 0.3,
                        'facial_abnormality': 0.25,
                        'audio_abnormality': 0.2,
                        'eye_evidence': {'blink_rate': 24.0, 'gaze_changes': 3},
                        'facial_evidence': {'au4_peak': 0.3, 'au15_peak': 0.4},
                        'audio_evidence': {'pitch_change': 18.5, 'pauses': 2}
                    },
                    {
                        'start_time': time.time() - 20,
                        'end_time': time.time() - 15,
                        'duration': 5.0,
                        'severity': '可疑',
                        'credibility': 0.45,
                        'eye_abnormality': 0.4,
                        'facial_abnormality': 0.45,
                        'audio_abnormality': 0.4,
                        'eye_evidence': {'blink_rate': 28.0, 'gaze_changes': 5},
                        'facial_evidence': {'au4_peak': 0.5, 'au15_peak': 0.6},
                        'audio_evidence': {'pitch_change': 25.5, 'pauses': 3}
                    }
                ],
                'total_periods': 2,
                'high_severity_periods': 0,
                'medium_severity_periods': 1,
                'low_severity_periods': 1
            }
        }
        
        # 创建PDF生成器
        pdf_generator = PDFReportGenerator()
        
        # 1. 测试保存到临时文件
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
            tmp_path = tmp.name
        
        print(f"   📄 保存到临时文件: {tmp_path}")
        success = pdf_generator.generate_report(test_data, tmp_path)
        
        if success and os.path.exists(tmp_path):
            print(f"   ✅ 成功保存到临时文件: {tmp_path}")
            os.remove(tmp_path)
        else:
            print(f"   ❌ 临时文件保存失败")
            return False
        
        # 2. 测试保存到当前目录
        current_dir_path = os.path.join(os.getcwd(), f'test_pdf_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
        print(f"   📄 保存到当前目录: {current_dir_path}")
        success = pdf_generator.generate_report(test_data, current_dir_path)
        
        if success and os.path.exists(current_dir_path):
            print(f"   ✅ 成功保存到当前目录: {current_dir_path}")
            os.remove(current_dir_path)
        else:
            print(f"   ❌ 当前目录保存失败")
            return False
        
        # 3. 测试保存到桌面
        desktop_path = os.path.expanduser("~/Desktop")
        if os.path.exists(desktop_path):
            desktop_file_path = os.path.join(desktop_path, f'test_pdf_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
            print(f"   📄 保存到桌面: {desktop_file_path}")
            success = pdf_generator.generate_report(test_data, desktop_file_path)
            
            if success and os.path.exists(desktop_file_path):
                print(f"   ✅ 成功保存到桌面: {desktop_file_path}")
                os.remove(desktop_file_path)
            else:
                print(f"   ❌ 桌面保存失败")
                return False
        else:
            print("   ⚠️ 桌面路径不存在，跳过测试")
        
        # 4. 测试保存到不存在的目录
        nonexistent_dir = os.path.join(os.getcwd(), 'test_pdf_dir', 'nested_dir')
        nonexistent_path = os.path.join(nonexistent_dir, f'test_pdf_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
        print(f"   📄 保存到不存在的目录: {nonexistent_path}")
        
        success = pdf_generator.generate_report(test_data, nonexistent_path)
        
        if success and os.path.exists(nonexistent_path):
            print(f"   ✅ 成功保存到新创建的目录: {nonexistent_path}")
            os.remove(nonexistent_path)
            os.rmdir(os.path.dirname(nonexistent_path))
            os.rmdir(os.path.dirname(os.path.dirname(nonexistent_path)))
        else:
            print(f"   ❌ 新创建目录保存失败")
            return False
            
        print("   ✅ 所有PDF保存测试通过")
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始测试PDF保存修复...")
    print("=" * 60)
    
    success = test_pdf_save_fix()
    
    if success:
        print("\n🎉 测试成功！")
        print("✅ PDF保存修复有效")
        print("💡 现在PDF应该可以正常保存了")
    else:
        print("\n❌ 测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
