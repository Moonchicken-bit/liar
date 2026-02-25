#!/usr/bin/env python3
"""
真实场景测试
模拟用户实际使用时的场景
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_real_scenario():
    """测试真实使用场景"""
    print("🎯 测试真实使用场景...")
    
    try:
        from PyQt5.QtWidgets import QApplication, QMainWindow
        from gui import LieDetectionGUI
        
        # 创建应用
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建GUI
        window = LieDetectionGUI()
        window.show()
        
        print("✅ GUI创建并显示成功")
        
        # 模拟用户操作流程
        print("\n📋 模拟用户操作流程:")
        
        # 1. 开始分析
        print("1. 模拟开始分析...")
        window.start_analysis()
        print("   ✅ 开始分析成功")
        
        # 2. 模拟一些分析数据
        print("2. 模拟分析数据...")
        for i in range(10):
            # 模拟视频帧处理
            import numpy as np
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            
            # 模拟有面部检测的情况
            results = {
                'has_face': True,
                'landmarks': [(100, 100), (200, 100), (150, 150)],
                'landmarks_3d': np.array([[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]),
                'frame_shape': (480, 640, 3)
            }
            
            # 模拟眼部分析
            eye_landmarks = {
                'left_eye': [(100, 100), (120, 100), (110, 110)],
                'right_eye': [(200, 100), (220, 100), (210, 110)],
                'left_iris': [(110, 110)],
                'right_iris': [(210, 110)]
            }
            
            window.eye_analyzer.detect_blink(eye_landmarks['left_eye'], eye_landmarks['right_eye'])
            window.eye_analyzer.analyze_pupil_dilation(eye_landmarks['left_iris'], eye_landmarks['right_iris'])
            window.eye_analyzer.detect_gaze_direction(
                results['landmarks_3d'], 
                eye_landmarks['left_iris'], 
                eye_landmarks['right_iris']
            )
            
            # 模拟面部分析
            mouth_landmarks = [(150, 150), (160, 150), (155, 160)]
            eyebrow_landmarks = [(100, 90), (200, 90)]
            
            window.facial_analyzer.detect_mouth_micro_expression(mouth_landmarks)
            window.facial_analyzer.estimate_action_units(results['landmarks_3d'], eyebrow_landmarks)
            window.facial_analyzer.calculate_head_pose(results['landmarks_3d'], results['frame_shape'])
            
            # 模拟语音分析
            window.audio_analyzer.analyze_audio_chunk()
            
            # 模拟研判
            eye_metrics = window.eye_analyzer.get_current_metrics()
            facial_metrics = window.facial_analyzer.get_current_metrics()
            audio_metrics = window.audio_analyzer.get_current_metrics()
            
            window.judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
            
            time.sleep(0.1)  # 模拟实时处理
        
        print("   ✅ 分析数据模拟完成")
        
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
        print(f"   研判历史: {len(window.judgment_model.credibility_history)}条")
        
        # 5. 尝试生成PDF（不显示文件对话框）
        print("5. 测试PDF生成（跳过文件对话框）...")
        
        try:
            # 直接调用PDF生成逻辑，跳过文件对话框
            judgment_result = window.judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
            timeline_analysis = window.judgment_model.get_timeline_analysis()
            
            pdf_data = {
                'analysis_duration': '10秒',
                'data_quality': '良好',
                'judgment_result': judgment_result,
                'eye_metrics': eye_metrics,
                'facial_metrics': facial_metrics,
                'audio_metrics': audio_metrics,
                'timeline_analysis': timeline_analysis
            }
            
            # 直接生成PDF，不通过文件对话框
            output_path = f'真实场景测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf'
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
        
        print("\n🎉 真实场景测试完成！")
        return True
        
    except Exception as e:
        print(f"❌ 真实场景测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始真实场景测试...")
    print("=" * 60)
    
    success = test_real_scenario()
    
    if success:
        print("\n✅ 真实场景测试成功！")
        print("💡 如果您的使用场景与此不同，请描述具体的使用步骤")
    else:
        print("\n❌ 真实场景测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
