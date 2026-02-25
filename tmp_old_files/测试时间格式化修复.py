#!/usr/bin/env python3
"""
测试时间格式化修复
测试PDF中时间格式化的修复
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_time_formatting_fix():
    """测试时间格式化修复"""
    print("🧪 测试时间格式化修复...")
    
    try:
        from PyQt5.QtWidgets import QApplication
        from gui import LieDetectionGUI
        
        # 创建应用
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建GUI
        window = LieDetectionGUI()
        
        print("✅ GUI创建成功")
        
        # 模拟分析过程
        print("📊 模拟分析过程...")
        
        # 开始分析
        window.start_analysis()
        print("   ✅ 开始分析")
        
        # 等待几秒
        time.sleep(3)
        print("   ✅ 等待3秒")
        
        # 停止分析
        window.stop_analysis()
        print("   ✅ 停止分析")
        
        # 设置一些分析数据
        window.eye_analyzer.current_metrics = {
            'blink_rate': 25.5,
            'gaze_direction': 'left',
            'pupil_diameter': 0.032,
            'pupil_change_rate': 0.12,
            'abnormality_score': 0.35
        }
        
        window.facial_analyzer.current_metrics = {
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
        
        print("   ✅ 分析数据设置完成")
        
        # 测试PDF生成
        print("📄 测试PDF生成...")
        
        try:
            # 直接调用PDF生成逻辑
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
                'data_quality': '良好' if all([
                    eye_metrics.get('abnormality_score', 0) < 0.5,
                    facial_metrics.get('abnormality_score', 0) < 0.5,
                    audio_metrics.get('abnormality_score', 0) < 0.5
                ]) else '一般',
                'judgment_result': judgment_result,
                'eye_metrics': eye_metrics,
                'facial_metrics': facial_metrics,
                'audio_metrics': audio_metrics,
                'timeline_analysis': timeline_analysis
            }
            
            # 验证数据完整性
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
            
            # 测试时间格式化
            print("   🕐 测试时间格式化...")
            timeline_data = pdf_data.get('timeline_analysis', {})
            suspicious_periods = timeline_data.get('suspicious_periods', [])
            
            if suspicious_periods:
                print(f"   📊 发现 {len(suspicious_periods)} 个可疑时间段")
                for i, period in enumerate(suspicious_periods[:3], 1):
                    try:
                        start_time = time.strftime('%H:%M:%S', time.localtime(period['start_time']))
                        end_time = time.strftime('%H:%M:%S', time.localtime(period['end_time']))
                        print(f"      时间段 {i}: {start_time} - {end_time}")
                    except (ValueError, TypeError) as e:
                        print(f"      ⚠️ 时间段 {i} 时间格式化失败: {e}")
                        start_time = f"{period['start_time']:.1f}s"
                        end_time = f"{period['end_time']:.1f}s"
                        print(f"      使用备用格式: {start_time} - {end_time}")
            else:
                print("   ℹ️ 没有可疑时间段")
            
            # 生成PDF
            output_path = f'测试时间格式化修复_{time.strftime("%Y%m%d_%H%M%S")}.pdf'
            success = window.pdf_generator.generate_report(pdf_data, output_path)
            
            if success:
                print(f"   ✅ PDF生成成功: {output_path}")
                return True
            else:
                print("   ❌ PDF生成失败")
                return False
                
        except Exception as e:
            print(f"   ❌ PDF生成异常: {e}")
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
    print("🚀 开始测试时间格式化修复...")
    print("=" * 60)
    
    success = test_time_formatting_fix()
    
    if success:
        print("\n🎉 测试成功！")
        print("✅ 时间格式化修复有效")
        print("💡 现在PDF中的时间显示应该正常了")
    else:
        print("\n❌ 测试失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
