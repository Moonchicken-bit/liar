#!/usr/bin/env python3
"""
简化真实测试
不涉及复杂的分析逻辑，只测试PDF生成
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_simple_real_scenario():
    """测试简化的真实场景"""
    print("🎯 测试简化的真实场景...")
    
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
        
        # 1. 设置分析状态
        print("1. 设置分析状态...")
        window.is_analyzing = False  # 确保不在分析状态
        window.start_time = time.time() - 60  # 模拟60秒的分析时间
        
        # 2. 设置一些历史数据
        print("2. 设置历史数据...")
        window.judgment_model.credibility_history = [
            {'timestamp': time.time() - 60, 'score': 0.8},
            {'timestamp': time.time() - 50, 'score': 0.75},
            {'timestamp': time.time() - 40, 'score': 0.7},
            {'timestamp': time.time() - 30, 'score': 0.65},
            {'timestamp': time.time() - 20, 'score': 0.6},
            {'timestamp': time.time() - 10, 'score': 0.55}
        ]
        
        # 3. 设置当前分析数据
        print("3. 设置当前分析数据...")
        window.eye_analyzer.current_metrics = {
            'blink_rate': 25.5,
            'blink_count': 15,
            'gaze_direction': 'left',
            'gaze_statistics': {'left': 0.6, 'center': 0.3, 'right': 0.1},
            'pupil_diameter': 0.032,
            'pupil_change_rate': 0.12,
            'abnormality_score': 0.35
        }
        
        window.facial_analyzer.current_metrics = {
            'mouth': {'micro_expression_intensity': 0.4},
            'action_units': {'AU4': 0.3, 'AU12': 0.1, 'AU14': 0.2, 'AU15': 0.4, 'AU23': 0.25},
            'head_pose': {'pitch': 2.5, 'yaw': -1.2, 'roll': 0.8},
            'head_movement': {'nod_frequency': 5, 'shake_frequency': 3},
            'abnormality_score': 0.28
        }
        
        window.audio_analyzer.current_metrics = {
            'pitch': {'current_pitch': 195.2, 'pitch_change': 25.3},
            'pause': {'pause_count': 8, 'avg_pause_duration': 2.1},
            'energy': {'current_energy': 0.65, 'energy_change': 0.15},
            'is_speaking': True,
            'abnormality_score': 0.22
        }
        
        print("   ✅ 数据设置完成")
        
        # 4. 检查数据状态
        print("4. 检查数据状态...")
        eye_metrics = window.eye_analyzer.get_current_metrics()
        facial_metrics = window.facial_analyzer.get_current_metrics()
        audio_metrics = window.audio_analyzer.get_current_metrics()
        
        print(f"   眼部数据: {len(eye_metrics) if eye_metrics else 0}项")
        print(f"   面部数据: {len(facial_metrics) if facial_metrics else 0}项")
        print(f"   语音数据: {len(audio_metrics) if audio_metrics else 0}项")
        print(f"   研判历史: {len(window.judgment_model.credibility_history)}条")
        
        # 5. 测试PDF生成逻辑
        print("5. 测试PDF生成逻辑...")
        
        try:
            # 获取当前分析数据
            print("   获取眼部数据...")
            eye_metrics = window.eye_analyzer.get_current_metrics()
            if not eye_metrics:
                print("   ⚠️ 眼部数据为空，使用默认值")
                eye_metrics = {
                    'blink_rate': 0,
                    'gaze_direction': 'center',
                    'pupil_diameter': 0.035,
                    'pupil_change_rate': 0,
                    'abnormality_score': 0
                }
            
            print("   获取面部数据...")
            facial_metrics = window.facial_analyzer.get_current_metrics()
            if not facial_metrics:
                print("   ⚠️ 面部数据为空，使用默认值")
                facial_metrics = {
                    'action_units': {'AU4': 0, 'AU12': 0, 'AU14': 0, 'AU15': 0, 'AU23': 0},
                    'head_pose': {'pitch': 0, 'yaw': 0, 'roll': 0},
                    'head_movement': {'nod_frequency': 0, 'shake_frequency': 0},
                    'abnormality_score': 0
                }
            
            print("   获取语音数据...")
            audio_metrics = window.audio_analyzer.get_current_metrics()
            if not audio_metrics:
                print("   ⚠️ 语音数据为空，使用默认值")
                audio_metrics = {
                    'pitch': {'current_pitch': 0, 'pitch_change': 0},
                    'pause': {'pause_count': 0, 'avg_pause_duration': 0},
                    'abnormality_score': 0
                }
            
            print("   计算研判结果...")
            judgment_result = window.judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
            if not judgment_result:
                print("   ⚠️ 研判结果为空，使用默认值")
                judgment_result = {
                    'credibility_score': 0.5,
                    'judgment_label': '未知',
                    'confidence': 0.5,
                    'judgment_description': '数据不足，无法进行准确研判',
                    'modality_scores': {'eye': 0.5, 'facial': 0.5, 'audio': 0.5}
                }
            
            print("   获取时间段分析数据...")
            timeline_analysis = window.judgment_model.get_timeline_analysis()
            if not timeline_analysis:
                print("   ⚠️ 时间段分析数据为空，使用默认值")
                timeline_analysis = {
                    'suspicious_periods': [],
                    'total_periods': 0,
                    'high_severity_periods': [],
                    'medium_severity_periods': [],
                    'low_severity_periods': []
                }
            
            print("   准备PDF数据...")
            pdf_data = {
                'analysis_duration': '60秒',
                'data_quality': '良好',
                'judgment_result': judgment_result,
                'eye_metrics': eye_metrics,
                'facial_metrics': facial_metrics,
                'audio_metrics': audio_metrics,
                'timeline_analysis': timeline_analysis
            }
            
            print("   验证数据完整性...")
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
            
            # 生成PDF
            print("   生成PDF...")
            output_path = f'简化真实测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf'
            success = window.pdf_generator.generate_report(pdf_data, output_path)
            
            if success:
                print(f"   ✅ PDF生成成功: {output_path}")
            else:
                print("   ❌ PDF生成失败")
                return False
                
        except Exception as e:
            print(f"   ❌ PDF生成异常: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        print("\n🎉 简化真实场景测试完成！")
        return True
        
    except Exception as e:
        print(f"❌ 简化真实场景测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始简化真实场景测试...")
    print("=" * 60)
    
    success = test_simple_real_scenario()
    
    if success:
        print("\n✅ 简化真实场景测试成功！")
        print("💡 这说明PDF生成功能在正常情况下是工作的")
        print("💡 如果您仍然遇到问题，可能是以下原因：")
        print("   1. 分析状态不正确（需要先停止分析）")
        print("   2. 数据收集时间不足")
        print("   3. 文件保存路径问题")
        print("   4. 权限问题")
    else:
        print("\n❌ 简化真实场景测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
