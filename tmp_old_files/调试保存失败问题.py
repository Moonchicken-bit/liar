#!/usr/bin/env python3
"""
调试保存失败问题
详细调试PDF保存过程中的问题
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def debug_save_failure():
    """调试保存失败问题"""
    print("🔍 调试保存失败问题...")
    
    try:
        from PyQt5.QtWidgets import QApplication, QFileDialog, QMessageBox
        from gui import LieDetectionGUI
        
        # 创建应用
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建GUI
        window = LieDetectionGUI()
        
        print("✅ GUI创建成功")
        
        # 模拟分析状态
        print("📊 设置分析状态...")
        window.is_analyzing = False
        window.start_time = time.time() - 60  # 模拟60秒分析
        
        # 设置分析数据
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
        
        print("✅ 分析数据设置完成")
        
        # 手动执行generate_report的每个步骤
        print("\n🔍 逐步调试PDF生成过程...")
        
        # 步骤1: 检查分析状态
        print("步骤1: 检查分析状态")
        if window.is_analyzing:
            print("   ❌ 仍在分析状态")
            return False
        else:
            print("   ✅ 已停止分析")
        
        if not window.start_time:
            print("   ❌ 没有开始时间")
            return False
        else:
            print("   ✅ 有开始时间")
        
        # 步骤2: 计算分析时长
        print("步骤2: 计算分析时长")
        analysis_duration = "未知"
        if window.start_time:
            duration_seconds = time.time() - window.start_time
            minutes = int(duration_seconds // 60)
            seconds = int(duration_seconds % 60)
            analysis_duration = f"{minutes}分{seconds}秒"
            print(f"   ✅ 分析时长: {analysis_duration}")
        
        # 步骤3: 获取分析数据
        print("步骤3: 获取分析数据")
        
        eye_metrics = window.eye_analyzer.get_current_metrics()
        print(f"   眼部数据: {len(eye_metrics) if eye_metrics else 0}项")
        if not eye_metrics:
            print("   ⚠️ 眼部数据为空，使用默认值")
            eye_metrics = {
                'blink_rate': 0,
                'gaze_direction': 'center',
                'pupil_diameter': 0.035,
                'pupil_change_rate': 0,
                'abnormality_score': 0
            }
        
        facial_metrics = window.facial_analyzer.get_current_metrics()
        print(f"   面部数据: {len(facial_metrics) if facial_metrics else 0}项")
        if not facial_metrics:
            print("   ⚠️ 面部数据为空，使用默认值")
            facial_metrics = {
                'action_units': {'AU4': 0, 'AU12': 0, 'AU14': 0, 'AU15': 0, 'AU23': 0},
                'head_pose': {'pitch': 0, 'yaw': 0, 'roll': 0},
                'head_movement': {'nod_frequency': 0, 'shake_frequency': 0},
                'abnormality_score': 0
            }
        
        audio_metrics = window.audio_analyzer.get_current_metrics()
        print(f"   语音数据: {len(audio_metrics) if audio_metrics else 0}项")
        if not audio_metrics:
            print("   ⚠️ 语音数据为空，使用默认值")
            audio_metrics = {
                'pitch': {'current_pitch': 0, 'pitch_change': 0},
                'pause': {'pause_count': 0, 'avg_pause_duration': 0},
                'abnormality_score': 0
            }
        
        # 步骤4: 计算研判结果
        print("步骤4: 计算研判结果")
        judgment_result = window.judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
        print(f"   研判结果: {judgment_result.get('judgment_label', '未知') if judgment_result else '无'}")
        if not judgment_result:
            print("   ⚠️ 研判结果为空，使用默认值")
            judgment_result = {
                'credibility_score': 0.5,
                'judgment_label': '未知',
                'confidence': 0.5,
                'judgment_description': '数据不足，无法进行准确研判',
                'modality_scores': {'eye': 0.5, 'facial': 0.5, 'audio': 0.5}
            }
        
        # 步骤5: 获取时间段分析数据
        print("步骤5: 获取时间段分析数据")
        timeline_analysis = window.judgment_model.get_timeline_analysis()
        print(f"   时间段分析: {len(timeline_analysis) if timeline_analysis else 0}项")
        if not timeline_analysis:
            print("   ⚠️ 时间段分析数据为空，使用默认值")
            timeline_analysis = {
                'suspicious_periods': [],
                'total_periods': 0,
                'high_severity_periods': [],
                'medium_severity_periods': [],
                'low_severity_periods': []
            }
        
        # 步骤6: 准备PDF数据
        print("步骤6: 准备PDF数据")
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
        print(f"   PDF数据字段: {list(pdf_data.keys())}")
        
        # 步骤7: 验证数据完整性
        print("步骤7: 验证数据完整性")
        required_keys = ['analysis_duration', 'data_quality', 'judgment_result', 
                       'eye_metrics', 'facial_metrics', 'audio_metrics', 'timeline_analysis']
        
        for key in required_keys:
            if key not in pdf_data:
                print(f"   ❌ 缺少必要的数据字段: {key}")
                return False
            if pdf_data[key] is None:
                print(f"   ❌ 数据字段为空: {key}")
                return False
            print(f"   ✅ {key}: 正常")
        
        print("   ✅ 数据完整性验证通过")
        
        # 步骤8: 测试文件对话框
        print("步骤8: 测试文件对话框")
        default_path = os.path.expanduser("~/Desktop")
        if not os.path.exists(default_path):
            default_path = os.getcwd()
        
        print(f"   默认路径: {default_path}")
        print(f"   路径存在: {os.path.exists(default_path)}")
        print(f"   路径可写: {os.access(default_path, os.W_OK)}")
        
        # 测试文件对话框（不实际显示）
        test_file_path = os.path.join(default_path, f'调试测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf')
        print(f"   测试文件路径: {test_file_path}")
        
        # 步骤9: 测试PDF生成
        print("步骤9: 测试PDF生成")
        try:
            success = window.pdf_generator.generate_report(pdf_data, test_file_path)
            if success:
                print("   ✅ PDF生成成功")
                if os.path.exists(test_file_path):
                    file_size = os.path.getsize(test_file_path)
                    print(f"   ✅ 文件已创建: {file_size} 字节")
                    # 清理测试文件
                    try:
                        os.remove(test_file_path)
                        print("   ✅ 测试文件已清理")
                    except:
                        pass
                else:
                    print("   ❌ 文件未创建")
                    return False
            else:
                print("   ❌ PDF生成失败")
                return False
        except Exception as e:
            print(f"   ❌ PDF生成异常: {e}")
            import traceback
            traceback.print_exc()
            return False
        
        print("\n🎉 所有步骤都成功！")
        return True
        
    except Exception as e:
        print(f"❌ 调试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始调试保存失败问题...")
    print("=" * 60)
    
    success = debug_save_failure()
    
    if success:
        print("\n✅ 调试完成！所有步骤都正常")
        print("💡 问题可能出现在文件对话框的交互上")
        print("💡 建议：")
        print("   1. 确保选择的是有效的文件路径")
        print("   2. 确保有写入权限")
        print("   3. 避免文件名包含特殊字符")
    else:
        print("\n❌ 调试发现问题！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
