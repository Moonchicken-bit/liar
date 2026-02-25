#!/usr/bin/env python3
"""
捕获PDF生成错误
详细记录PDF生成过程中的错误
"""

import sys
import os
import time
import traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def capture_pdf_error():
    """捕获PDF生成错误"""
    print("🎯 捕获PDF生成错误...")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from gui import LieDetectionGUI
        
        # 创建应用
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建GUI
        window = LieDetectionGUI()
        
        # 模拟真实使用场景
        print("📊 模拟真实使用场景...")
        
        # 设置一些历史数据
        window.judgment_model.credibility_history = [
            {'timestamp': time.time() - 60, 'score': 0.8},
            {'timestamp': time.time() - 50, 'score': 0.75},
            {'timestamp': time.time() - 40, 'score': 0.7},
            {'timestamp': time.time() - 30, 'score': 0.65},
            {'timestamp': time.time() - 20, 'score': 0.6},
            {'timestamp': time.time() - 10, 'score': 0.55}
        ]
        
        # 设置分析状态
        window.is_analyzing = False
        window.start_time = time.time() - 60
        
        # 模拟一些分析数据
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
        
        print("✅ 模拟数据设置完成")
        
        # 现在尝试生成PDF，并捕获所有可能的错误
        print("📄 尝试生成PDF...")
        
        try:
            # 直接调用generate_report方法
            window.generate_report()
            print("✅ PDF生成成功！")
            return True
            
        except Exception as e:
            print(f"❌ PDF生成失败: {e}")
            print(f"错误类型: {type(e).__name__}")
            print(f"错误详情: {str(e)}")
            print("\n完整错误堆栈:")
            traceback.print_exc()
            return False
            
    except Exception as e:
        print(f"❌ 捕获错误失败: {e}")
        traceback.print_exc()
        return False

def test_manual_pdf_generation():
    """手动测试PDF生成"""
    print("\n🔧 手动测试PDF生成...")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from gui import LieDetectionGUI
        
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        window = LieDetectionGUI()
        
        # 手动构建PDF数据
        print("📊 手动构建PDF数据...")
        
        # 获取当前数据
        eye_metrics = window.eye_analyzer.get_current_metrics()
        facial_metrics = window.facial_analyzer.get_current_metrics()
        audio_metrics = window.audio_analyzer.get_current_metrics()
        
        print(f"眼部数据: {eye_metrics}")
        print(f"面部数据: {facial_metrics}")
        print(f"语音数据: {audio_metrics}")
        
        # 计算研判结果
        judgment_result = window.judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
        print(f"研判结果: {judgment_result}")
        
        # 获取时间段分析
        timeline_analysis = window.judgment_model.get_timeline_analysis()
        print(f"时间段分析: {timeline_analysis}")
        
        # 构建PDF数据
        pdf_data = {
            'analysis_duration': '60秒',
            'data_quality': '良好',
            'judgment_result': judgment_result,
            'eye_metrics': eye_metrics,
            'facial_metrics': facial_metrics,
            'audio_metrics': audio_metrics,
            'timeline_analysis': timeline_analysis
        }
        
        print("📄 生成PDF...")
        output_path = f'手动测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf'
        success = window.pdf_generator.generate_report(pdf_data, output_path)
        
        if success:
            print(f"✅ 手动PDF生成成功: {output_path}")
            return True
        else:
            print("❌ 手动PDF生成失败")
            return False
            
    except Exception as e:
        print(f"❌ 手动测试失败: {e}")
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始捕获PDF生成错误...")
    print("=" * 60)
    
    # 测试1: 捕获GUI PDF生成错误
    print("测试1: 捕获GUI PDF生成错误")
    success1 = capture_pdf_error()
    
    # 测试2: 手动PDF生成测试
    print("\n测试2: 手动PDF生成测试")
    success2 = test_manual_pdf_generation()
    
    print("\n" + "=" * 60)
    print("📋 测试结果总结:")
    print(f"   GUI PDF生成: {'✅ 成功' if success1 else '❌ 失败'}")
    print(f"   手动PDF生成: {'✅ 成功' if success2 else '❌ 失败'}")
    
    if success1 and success2:
        print("\n🎉 所有测试都成功！PDF生成功能正常。")
        print("💡 如果GUI中仍然报错，可能是以下原因：")
        print("   1. 分析状态不正确（需要先停止分析）")
        print("   2. 数据收集时间不足")
        print("   3. 文件保存路径问题")
    else:
        print("\n❌ 发现问题！请检查上述错误信息。")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
