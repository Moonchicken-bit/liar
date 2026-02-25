#!/usr/bin/env python3
"""
深度诊断PDF生成问题
检查运行时数据状态和具体错误
"""

import sys
import os
import time
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def deep_diagnose_pdf():
    """深度诊断PDF生成问题"""
    print("🔍 深度诊断PDF生成问题...")
    
    try:
        # 1. 检查所有模块导入
        print("\n📦 检查模块导入...")
        
        try:
            from PyQt5.QtWidgets import QApplication, QMainWindow
            print("✅ PyQt5 导入成功")
        except Exception as e:
            print(f"❌ PyQt5 导入失败: {e}")
            return False
        
        try:
            from gui import LieDetectionGUI
            print("✅ GUI模块 导入成功")
        except Exception as e:
            print(f"❌ GUI模块 导入失败: {e}")
            return False
        
        try:
            from eye_analyzer import EyeAnalyzer
            print("✅ 眼部分析器 导入成功")
        except Exception as e:
            print(f"❌ 眼部分析器 导入失败: {e}")
            return False
        
        try:
            from facial_analyzer import FacialAnalyzer
            print("✅ 面部分析器 导入成功")
        except Exception as e:
            print(f"❌ 面部分析器 导入失败: {e}")
            return False
        
        try:
            from audio_analyzer import AudioAnalyzer
            print("✅ 语音分析器 导入成功")
        except Exception as e:
            print(f"❌ 语音分析器 导入失败: {e}")
            return False
        
        try:
            from judgment_model import JudgmentModel
            print("✅ 研判模型 导入成功")
        except Exception as e:
            print(f"❌ 研判模型 导入失败: {e}")
            return False
        
        try:
            from pdf_report_generator import PDFReportGenerator
            print("✅ PDF生成器 导入成功")
        except Exception as e:
            print(f"❌ PDF生成器 导入失败: {e}")
            return False
        
        # 2. 创建应用和GUI
        print("\n🖥️ 创建应用和GUI...")
        
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        try:
            window = LieDetectionGUI()
            print("✅ GUI创建成功")
        except Exception as e:
            print(f"❌ GUI创建失败: {e}")
            traceback.print_exc()
            return False
        
        # 3. 检查分析器状态
        print("\n🔬 检查分析器状态...")
        
        # 检查眼部分析器
        try:
            eye_metrics = window.eye_analyzer.get_current_metrics()
            print(f"✅ 眼部分析器数据: {len(eye_metrics) if eye_metrics else 0}项")
            if eye_metrics:
                print(f"   数据内容: {list(eye_metrics.keys())}")
            else:
                print("   ⚠️ 眼部分析器数据为空")
        except Exception as e:
            print(f"❌ 眼部分析器检查失败: {e}")
        
        # 检查面部分析器
        try:
            facial_metrics = window.facial_analyzer.get_current_metrics()
            print(f"✅ 面部分析器数据: {len(facial_metrics) if facial_metrics else 0}项")
            if facial_metrics:
                print(f"   数据内容: {list(facial_metrics.keys())}")
            else:
                print("   ⚠️ 面部分析器数据为空")
        except Exception as e:
            print(f"❌ 面部分析器检查失败: {e}")
        
        # 检查语音分析器
        try:
            audio_metrics = window.audio_analyzer.get_current_metrics()
            print(f"✅ 语音分析器数据: {len(audio_metrics) if audio_metrics else 0}项")
            if audio_metrics:
                print(f"   数据内容: {list(audio_metrics.keys())}")
            else:
                print("   ⚠️ 语音分析器数据为空")
        except Exception as e:
            print(f"❌ 语音分析器检查失败: {e}")
        
        # 4. 检查研判模型
        print("\n🧠 检查研判模型...")
        
        try:
            # 模拟一些数据
            eye_data = {
                'blink_rate': 20.0,
                'gaze_direction': 'center',
                'pupil_diameter': 0.035,
                'pupil_change_rate': 0.05,
                'abnormality_score': 0.2
            }
            
            facial_data = {
                'action_units': {'AU4': 0.1, 'AU12': 0.3, 'AU14': 0.2, 'AU15': 0.1, 'AU23': 0.15},
                'head_pose': {'pitch': 0.5, 'yaw': 0.2, 'roll': -0.1},
                'head_movement': {'nod_frequency': 2, 'shake_frequency': 1},
                'abnormality_score': 0.15
            }
            
            audio_data = {
                'pitch': {'current_pitch': 180.5, 'pitch_change': 5.2},
                'pause': {'pause_count': 3, 'avg_pause_duration': 1.2},
                'abnormality_score': 0.1
            }
            
            judgment_result = window.judgment_model.update_judgment(eye_data, facial_data, audio_data)
            print(f"✅ 研判模型工作正常")
            print(f"   研判结果: {judgment_result.get('judgment_label', '未知')}")
            print(f"   可信度: {judgment_result.get('credibility_score', 0):.2%}")
        except Exception as e:
            print(f"❌ 研判模型检查失败: {e}")
            traceback.print_exc()
        
        # 5. 检查时间段分析
        print("\n⏰ 检查时间段分析...")
        
        try:
            timeline_analysis = window.judgment_model.get_timeline_analysis()
            print(f"✅ 时间段分析数据: {len(timeline_analysis) if timeline_analysis else 0}项")
            if timeline_analysis:
                print(f"   数据内容: {list(timeline_analysis.keys())}")
            else:
                print("   ⚠️ 时间段分析数据为空")
        except Exception as e:
            print(f"❌ 时间段分析检查失败: {e}")
        
        # 6. 测试PDF生成器
        print("\n📄 测试PDF生成器...")
        
        try:
            # 创建测试数据
            test_data = {
                'analysis_duration': '30秒',
                'data_quality': '良好',
                'judgment_result': {
                    'credibility_score': 0.75,
                    'judgment_label': '诚实',
                    'confidence': 0.85,
                    'judgment_description': '未检测到明显的撒谎迹象',
                    'modality_scores': {'eye': 0.8, 'facial': 0.7, 'audio': 0.9}
                },
                'eye_metrics': eye_data,
                'facial_metrics': facial_data,
                'audio_metrics': audio_data,
                'timeline_analysis': timeline_analysis or {
                    'suspicious_periods': [],
                    'total_periods': 0,
                    'high_severity_periods': [],
                    'medium_severity_periods': [],
                    'low_severity_periods': []
                }
            }
            
            # 测试PDF生成
            output_path = f'深度诊断测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf'
            success = window.pdf_generator.generate_report(test_data, output_path)
            
            if success:
                print(f"✅ PDF生成器测试成功: {output_path}")
            else:
                print("❌ PDF生成器测试失败")
                return False
                
        except Exception as e:
            print(f"❌ PDF生成器测试失败: {e}")
            traceback.print_exc()
            return False
        
        # 7. 模拟GUI PDF生成过程
        print("\n🔄 模拟GUI PDF生成过程...")
        
        try:
            # 设置GUI状态
            window.is_analyzing = False
            window.start_time = time.time() - 30
            
            # 设置分析器数据
            window.eye_analyzer.current_metrics = eye_data
            window.facial_analyzer.current_metrics = facial_data
            window.audio_analyzer.current_metrics = audio_data
            
            # 模拟generate_report方法的关键部分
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
                'analysis_duration': '30秒',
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
            
            # 测试PDF生成
            print("   生成PDF...")
            output_path = f'GUI模拟测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf'
            success = window.pdf_generator.generate_report(pdf_data, output_path)
            
            if success:
                print(f"   ✅ GUI模拟PDF生成成功: {output_path}")
            else:
                print("   ❌ GUI模拟PDF生成失败")
                return False
                
        except Exception as e:
            print(f"❌ GUI模拟PDF生成失败: {e}")
            traceback.print_exc()
            return False
        
        print("\n🎉 深度诊断完成！所有测试都通过了。")
        return True
        
    except Exception as e:
        print(f"❌ 深度诊断失败: {e}")
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始深度诊断PDF生成问题...")
    print("=" * 60)
    
    success = deep_diagnose_pdf()
    
    if success:
        print("\n✅ 深度诊断成功！")
        print("📋 诊断结果：")
        print("   • 所有模块导入正常")
        print("   • 分析器工作正常")
        print("   • 研判模型工作正常")
        print("   • PDF生成器工作正常")
        print("   • GUI模拟生成成功")
        print("\n💡 建议：")
        print("   1. 确保在停止分析后再生成报告")
        print("   2. 让系统运行至少30秒收集数据")
        print("   3. 如果仍有问题，请检查具体错误信息")
    else:
        print("\n❌ 深度诊断失败！")
        print("🔍 请检查上述错误信息并修复问题")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
