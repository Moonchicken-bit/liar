#!/usr/bin/env python3
"""
直接保存测试
绕过GUI界面直接测试PDF生成功能
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def direct_save_test():
    """直接保存测试"""
    print("🧪 直接保存测试...")
    
    try:
        from pdf_report_generator import PDFReportGenerator
        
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
                    }
                ]
            }
        }
        
        # 创建PDF生成器
        pdf_generator = PDFReportGenerator()
        
        # 测试多个保存位置
        test_locations = [
            {
                'name': '当前目录',
                'path': os.path.join(os.getcwd(), f'直接保存测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
            },
            {
                'name': '临时目录',
                'path': os.path.join(os.environ.get('TEMP', '/tmp'), f'直接保存测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
            },
            {
                'name': '桌面',
                'path': os.path.join(os.path.expanduser('~/Desktop'), f'直接保存测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
            },
            {
                'name': '新建目录',
                'path': os.path.join(os.getcwd(), 'test_output', f'直接保存测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
            }
        ]
        
        for location in test_locations:
            print(f"\n📄 测试保存到{location['name']}: {location['path']}")
            
            # 确保目录存在
            output_dir = os.path.dirname(location['path'])
            if not os.path.exists(output_dir):
                try:
                    os.makedirs(output_dir, exist_ok=True)
                    print(f"   ✅ 创建目录: {output_dir}")
                except Exception as e:
                    print(f"   ❌ 创建目录失败: {e}")
                    continue
            
            # 测试文件权限
            try:
                with open(location['path'], 'w') as test_file:
                    test_file.write('test')
                os.remove(location['path'])
                print(f"   ✅ 文件权限检查通过")
            except Exception as e:
                print(f"   ❌ 文件权限检查失败: {e}")
                continue
            
            # 生成PDF
            try:
                print(f"   📄 开始生成PDF...")
                success = pdf_generator.generate_report(test_data, location['path'])
                
                if success:
                    if os.path.exists(location['path']):
                        file_size = os.path.getsize(location['path'])
                        print(f"   ✅ PDF生成成功: {location['path']} (大小: {file_size} 字节)")
                    else:
                        print(f"   ❓ 奇怪: 返回成功但文件不存在: {location['path']}")
                else:
                    print(f"   ❌ PDF生成失败")
            except Exception as e:
                print(f"   ❌ PDF生成异常: {e}")
                import traceback
                traceback.print_exc()
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始直接保存测试...")
    print("=" * 60)
    
    success = direct_save_test()
    
    if success:
        print("\n🎉 测试完成！")
    else:
        print("\n❌ 测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
