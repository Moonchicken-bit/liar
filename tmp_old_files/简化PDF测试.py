#!/usr/bin/env python3
"""
简化PDF测试
快速测试PDF生成功能
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_simple_pdf():
    """测试简化PDF生成"""
    print("🧪 测试简化PDF生成...")
    
    try:
        # 导入PDF生成器
        from pdf_report_generator import PDFReportGenerator
        
        # 创建简单的测试数据
        test_data = {
            'analysis_duration': '30秒',
            'data_quality': '良好',
            'judgment_result': {
                'credibility_score': 0.75,
                'judgment_label': '诚实',
                'confidence': 0.85,
                'judgment_description': '未检测到明显的撒谎迹象',
                'modality_scores': {
                    'eye': 0.8,
                    'facial': 0.7,
                    'audio': 0.9
                }
            },
            'eye_metrics': {
                'blink_rate': 18.5,
                'gaze_direction': 'center',
                'pupil_diameter': 0.035,
                'pupil_change_rate': 0.05,
                'abnormality_score': 0.2
            },
            'facial_metrics': {
                'action_units': {
                    'AU4': 0.1,
                    'AU12': 0.3,
                    'AU14': 0.2,
                    'AU15': 0.1,
                    'AU23': 0.15
                },
                'head_pose': {
                    'pitch': 0.5,
                    'yaw': 0.2,
                    'roll': -0.1
                },
                'head_movement': {
                    'nod_frequency': 2,
                    'shake_frequency': 1
                },
                'abnormality_score': 0.15
            },
            'audio_metrics': {
                'pitch': {
                    'current_pitch': 180.5,
                    'pitch_change': 5.2
                },
                'pause': {
                    'pause_count': 3,
                    'avg_pause_duration': 1.2
                },
                'abnormality_score': 0.1
            },
            'timeline_analysis': {
                'suspicious_periods': [],
                'total_periods': 0,
                'high_severity_periods': [],
                'medium_severity_periods': [],
                'low_severity_periods': []
            }
        }
        
        # 创建PDF生成器
        pdf_generator = PDFReportGenerator()
        
        # 生成PDF
        output_path = f'简化PDF测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf'
        success = pdf_generator.generate_report(test_data, output_path)
        
        if success:
            print(f"✅ PDF生成成功: {output_path}")
            return True
        else:
            print("❌ PDF生成失败")
            return False
            
    except Exception as e:
        print(f"❌ PDF生成错误: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始简化PDF测试...")
    print("=" * 50)
    
    success = test_simple_pdf()
    
    if success:
        print("🎉 PDF生成测试成功！")
        print("✅ PDF生成器工作正常")
    else:
        print("❌ PDF生成测试失败！")
        print("🔍 请检查错误信息并修复问题")
    
    print("=" * 50)

if __name__ == '__main__':
    main()
