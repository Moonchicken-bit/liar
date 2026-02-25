#!/usr/bin/env python3
"""
模拟真实文件对话框
模拟用户点击生成报告后的完整流程
"""

import sys
import os
import time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def simulate_real_file_dialog():
    """模拟真实文件对话框交互"""
    print("🎭 模拟真实文件对话框交互...")
    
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
        window.start_time = time.time() - 60
        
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
        
        # 模拟generate_report方法的完整流程
        print("\n🔄 模拟generate_report完整流程...")
        
        try:
            # 检查分析状态
            print("1. 检查分析状态...")
            if window.is_analyzing:
                print("   ❌ 仍在分析状态")
                QMessageBox.warning(window, '警告', '请先停止分析再生成报告！')
                return False
            
            if not window.start_time:
                print("   ❌ 没有开始时间")
                QMessageBox.warning(window, '警告', '请先进行分析再生成报告！')
                return False
            
            print("   ✅ 分析状态检查通过")
            
            # 计算分析时长
            print("2. 计算分析时长...")
            analysis_duration = "未知"
            if window.start_time:
                duration_seconds = time.time() - window.start_time
                minutes = int(duration_seconds // 60)
                seconds = int(duration_seconds % 60)
                analysis_duration = f"{minutes}分{seconds}秒"
                print(f"   ✅ 分析时长: {analysis_duration}")
            
            # 获取分析数据
            print("3. 获取分析数据...")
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
            
            facial_metrics = window.facial_analyzer.get_current_metrics()
            if not facial_metrics:
                print("   ⚠️ 面部数据为空，使用默认值")
                facial_metrics = {
                    'action_units': {'AU4': 0, 'AU12': 0, 'AU14': 0, 'AU15': 0, 'AU23': 0},
                    'head_pose': {'pitch': 0, 'yaw': 0, 'roll': 0},
                    'head_movement': {'nod_frequency': 0, 'shake_frequency': 0},
                    'abnormality_score': 0
                }
            
            audio_metrics = window.audio_analyzer.get_current_metrics()
            if not audio_metrics:
                print("   ⚠️ 语音数据为空，使用默认值")
                audio_metrics = {
                    'pitch': {'current_pitch': 0, 'pitch_change': 0},
                    'pause': {'pause_count': 0, 'avg_pause_duration': 0},
                    'abnormality_score': 0
                }
            
            print("   ✅ 分析数据获取完成")
            
            # 计算研判结果
            print("4. 计算研判结果...")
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
            
            print("   ✅ 研判结果计算完成")
            
            # 获取时间段分析数据
            print("5. 获取时间段分析数据...")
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
            
            print("   ✅ 时间段分析数据获取完成")
            
            # 准备PDF数据
            print("6. 准备PDF数据...")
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
            
            print("   ✅ PDF数据准备完成")
            
            # 验证数据完整性
            print("7. 验证数据完整性...")
            required_keys = ['analysis_duration', 'data_quality', 'judgment_result', 
                           'eye_metrics', 'facial_metrics', 'audio_metrics', 'timeline_analysis']
            
            for key in required_keys:
                if key not in pdf_data:
                    print(f"   ❌ 缺少必要的数据字段: {key}")
                    QMessageBox.critical(window, '错误', f'缺少必要的数据字段: {key}')
                    return False
                if pdf_data[key] is None:
                    print(f"   ❌ 数据字段为空: {key}")
                    QMessageBox.critical(window, '错误', f'数据字段为空: {key}')
                    return False
            
            print("   ✅ 数据完整性验证通过")
            
            # 选择保存位置
            print("8. 选择保存位置...")
            default_path = os.path.expanduser("~/Desktop")
            if not os.path.exists(default_path):
                default_path = os.getcwd()
            
            print(f"   默认路径: {default_path}")
            
            # 模拟文件对话框
            print("   模拟文件对话框...")
            file_path, _ = QFileDialog.getSaveFileName(
                window, 
                '保存PDF分析报告', 
                os.path.join(default_path, f'撒谎分析报告_{time.strftime("%Y%m%d_%H%M%S")}.pdf'),
                'PDF文件 (*.pdf);;所有文件 (*)'
            )
            
            print(f"   选择的文件路径: {file_path}")
            
            if not file_path:
                print("   ❌ 用户取消保存")
                QMessageBox.information(window, '信息', '已取消保存')
                return False
            
            print("   ✅ 文件路径选择完成")
            
            # 生成PDF报告
            print("9. 生成PDF报告...")
            print(f"   输出路径: {file_path}")
            
            success = window.pdf_generator.generate_report(pdf_data, file_path)
            
            if success:
                print("   ✅ PDF报告生成成功！")
                QMessageBox.information(
                    window, 
                    '成功', 
                    f'PDF分析报告已生成！\n\n文件位置：\n{file_path}\n\n报告包含：\n• 研判结论和可信度评分\n• 眼部行为分析数据\n• 面部表情分析结果\n• 语音特征分析数据\n• 学术依据和参考文献'
                )
                return True
            else:
                print("   ❌ PDF报告生成失败")
                QMessageBox.critical(window, '错误', 'PDF报告生成失败，请检查数据完整性！')
                return False
            
        except Exception as e:
            print(f"❌ generate_report异常: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'生成PDF报告失败：\n{str(e)}')
            return False
        
    except Exception as e:
        print(f"❌ 模拟失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始模拟真实文件对话框...")
    print("=" * 60)
    
    success = simulate_real_file_dialog()
    
    if success:
        print("\n🎉 模拟成功！")
        print("✅ 所有步骤都正常完成")
        print("💡 如果您仍然遇到问题，可能是以下原因：")
        print("   1. 文件路径包含特殊字符")
        print("   2. 文件被其他程序占用")
        print("   3. 磁盘空间不足")
        print("   4. 权限问题")
    else:
        print("\n❌ 模拟失败！")
        print("🔍 请检查上述错误信息")
    
    print("=" * 60)

if __name__ == '__main__':
    main()
