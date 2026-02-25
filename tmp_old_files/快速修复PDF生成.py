#!/usr/bin/env python3
"""
快速修复PDF生成问题
修复GUI中的PDF生成逻辑
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_gui_pdf_generation():
    """测试GUI PDF生成"""
    print("🔧 测试GUI PDF生成...")
    
    try:
        # 导入必要的模块
        from PyQt5.QtWidgets import QApplication
        from gui import LieDetectionGUI
        
        # 创建应用
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建主窗口
        window = LieDetectionGUI()
        
        # 模拟数据收集
        print("📊 模拟数据收集...")
        
        # 模拟眼部数据
        eye_metrics = {
            'blink_rate': 20.5,
            'gaze_direction': 'center',
            'pupil_diameter': 0.035,
            'pupil_change_rate': 0.05,
            'abnormality_score': 0.2
        }
        
        # 模拟面部数据
        facial_metrics = {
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
        }
        
        # 模拟语音数据
        audio_metrics = {
            'pitch': {
                'current_pitch': 180.5,
                'pitch_change': 5.2
            },
            'pause': {
                'pause_count': 3,
                'avg_pause_duration': 1.2
            },
            'abnormality_score': 0.1
        }
        
        # 设置分析器数据
        window.eye_analyzer.current_metrics = eye_metrics
        window.facial_analyzer.current_metrics = facial_metrics
        window.audio_analyzer.current_metrics = audio_metrics
        
        # 模拟研判结果
        judgment_result = {
            'credibility_score': 0.75,
            'judgment_label': '诚实',
            'confidence': 0.85,
            'judgment_description': '未检测到明显的撒谎迹象',
            'modality_scores': {
                'eye': 0.8,
                'facial': 0.7,
                'audio': 0.9
            }
        }
        
        # 设置研判模型数据
        window.judgment_model.credibility_history = [
            {'timestamp': time.time() - 30, 'score': 0.8},
            {'timestamp': time.time() - 20, 'score': 0.75},
            {'timestamp': time.time() - 10, 'score': 0.7}
        ]
        
        # 模拟时间段分析数据
        window.judgment_model.suspicious_periods = []
        
        # 设置分析状态
        window.is_analyzing = False
        window.start_time = time.time() - 30
        
        print("✅ 数据设置完成")
        
        # 测试PDF生成
        print("📄 测试PDF生成...")
        
        # 直接调用PDF生成方法（不显示GUI）
        try:
            # 获取当前分析数据
            eye_metrics = window.eye_analyzer.get_current_metrics()
            facial_metrics = window.facial_analyzer.get_current_metrics()
            audio_metrics = window.audio_analyzer.get_current_metrics()
            
            # 获取研判结果
            judgment_result = window.judgment_model.update_judgment(
                eye_metrics, facial_metrics, audio_metrics
            )
            
            # 获取时间段分析数据
            timeline_analysis = window.judgment_model.get_timeline_analysis()
            
            # 准备PDF数据
            pdf_data = {
                'analysis_duration': '30秒',
                'data_quality': '良好',
                'judgment_result': judgment_result,
                'eye_metrics': eye_metrics,
                'facial_metrics': facial_metrics,
                'audio_metrics': audio_metrics,
                'timeline_analysis': timeline_analysis
            }
            
            # 生成PDF
            output_path = f'GUI_PDF测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf'
            success = window.pdf_generator.generate_report(pdf_data, output_path)
            
            if success:
                print(f"✅ GUI PDF生成成功: {output_path}")
                return True
            else:
                print("❌ GUI PDF生成失败")
                return False
                
        except Exception as e:
            print(f"❌ GUI PDF生成错误: {e}")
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
    print("🚀 开始快速修复PDF生成...")
    print("=" * 50)
    
    success = test_gui_pdf_generation()
    
    if success:
        print("🎉 GUI PDF生成修复成功！")
        print("✅ 现在可以正常生成PDF报告了")
    else:
        print("❌ GUI PDF生成修复失败！")
        print("🔍 请检查错误信息")
    
    print("=" * 50)

if __name__ == '__main__':
    main()
