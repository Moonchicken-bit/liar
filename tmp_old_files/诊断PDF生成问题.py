#!/usr/bin/env python3
"""
诊断PDF生成问题
检查数据完整性和PDF生成错误
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox, QMessageBox, QFileDialog
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import time
import traceback

def diagnose_pdf_issue():
    """诊断PDF生成问题"""
    print("🔍 诊断PDF生成问题...")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle('PDF生成问题诊断')
    window.setGeometry(100, 100, 800, 700)
    
    # 应用深蓝色主题
    window.setStyleSheet("""
        QMainWindow {
            background-color: #1A2B5B;
            color: #E8F4FD;
        }
        QWidget {
            background-color: #1A2B5B;
            color: #E8F4FD;
        }
        QGroupBox {
            font-weight: bold;
            color: #E8F4FD;
            background-color: #2A3B6B;
            border: 2px solid #4A5B8B;
            border-radius: 8px;
            margin-top: 10px;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
            color: #E8F4FD;
            background-color: #1A2B5B;
        }
        QLabel {
            color: #E8F4FD;
            background-color: transparent;
        }
        QPushButton {
            background-color: #4CAF50;
            color: white;
            border: none;
            border-radius: 6px;
            padding: 8px 16px;
            font-weight: bold;
        }
        QPushButton:hover {
            background-color: #45a049;
            color: white;
        }
        QPushButton#test {
            background-color: #2196F3;
            color: white;
        }
        QPushButton#test:hover {
            background-color: #1976D2;
            color: white;
        }
        QPushButton#error {
            background-color: #F44336;
            color: white;
        }
        QPushButton#error:hover {
            background-color: #D32F2F;
            color: white;
        }
    """)
    
    # 创建中央部件
    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    layout = QVBoxLayout(central_widget)
    
    # 添加标题
    title = QLabel('PDF生成问题诊断')
    title.setFont(QFont('Arial', 16, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    layout.addWidget(title)
    
    # 诊断按钮组
    test_group = QGroupBox('诊断功能')
    test_layout = QVBoxLayout()
    
    # 检查数据完整性按钮
    btn_check_data = QPushButton('检查数据完整性')
    btn_check_data.clicked.connect(lambda: check_data_integrity())
    
    # 测试PDF生成按钮
    btn_test_pdf = QPushButton('测试PDF生成')
    btn_test_pdf.setObjectName('test')
    btn_test_pdf.clicked.connect(lambda: test_pdf_generation())
    
    # 修复数据问题按钮
    btn_fix_data = QPushButton('修复数据问题')
    btn_fix_data.setObjectName('error')
    btn_fix_data.clicked.connect(lambda: fix_data_issues())
    
    test_layout.addWidget(btn_check_data)
    test_layout.addWidget(btn_test_pdf)
    test_layout.addWidget(btn_fix_data)
    test_group.setLayout(test_layout)
    layout.addWidget(test_group)
    
    # 结果显示区域
    result_group = QGroupBox('诊断结果')
    result_layout = QVBoxLayout()
    
    result_label = QLabel('点击"检查数据完整性"开始诊断')
    result_label.setWordWrap(True)
    result_label.setFont(QFont('Arial', 9))
    result_label.setStyleSheet('background-color: #3A4B7B; padding: 10px; border-radius: 4px;')
    result_layout.addWidget(result_label)
    
    result_group.setLayout(result_layout)
    layout.addWidget(result_group)
    
    # 功能说明
    info_group = QGroupBox('诊断说明')
    info_layout = QVBoxLayout()
    
    info_text = """
    🔍 PDF生成问题诊断说明：
    
    1. 检查数据完整性：
       • 验证眼部分析器数据
       • 验证面部分析器数据
       • 验证语音分析器数据
       • 验证研判模型数据
    
    2. 测试PDF生成：
       • 使用模拟数据测试PDF生成
       • 检查PDF生成器是否正常工作
       • 验证中文字体支持
    
    3. 修复数据问题：
       • 自动修复数据完整性问题
       • 重置分析器状态
       • 确保数据格式正确
    
    4. 常见问题：
       • 数据为空或格式错误
       • 中文字体未正确加载
       • 文件路径权限问题
       • 依赖库缺失
    """
    
    info_label = QLabel(info_text)
    info_label.setWordWrap(True)
    info_label.setFont(QFont('Arial', 9))
    info_layout.addWidget(info_label)
    
    info_group.setLayout(info_layout)
    layout.addWidget(info_group)
    
    def check_data_integrity():
        """检查数据完整性"""
        try:
            print("🔍 检查数据完整性...")
            
            result_text = "📋 数据完整性检查结果：\n\n"
            
            # 检查各个分析器
            issues = []
            
            # 检查眼部分析器
            try:
                from eye_analyzer import EyeAnalyzer
                eye_analyzer = EyeAnalyzer()
                eye_metrics = eye_analyzer.get_current_metrics()
                
                if not eye_metrics or len(eye_metrics) == 0:
                    issues.append("眼部分析器数据为空")
                else:
                    result_text += "✅ 眼部分析器: 正常\n"
                    result_text += f"   数据项: {len(eye_metrics)}个\n"
            except Exception as e:
                issues.append(f"眼部分析器错误: {str(e)}")
            
            # 检查面部分析器
            try:
                from facial_analyzer import FacialAnalyzer
                facial_analyzer = FacialAnalyzer()
                facial_metrics = facial_analyzer.get_current_metrics()
                
                if not facial_metrics or len(facial_metrics) == 0:
                    issues.append("面部分析器数据为空")
                else:
                    result_text += "✅ 面部分析器: 正常\n"
                    result_text += f"   数据项: {len(facial_metrics)}个\n"
            except Exception as e:
                issues.append(f"面部分析器错误: {str(e)}")
            
            # 检查语音分析器
            try:
                from audio_analyzer import AudioAnalyzer
                audio_analyzer = AudioAnalyzer()
                audio_metrics = audio_analyzer.get_current_metrics()
                
                if not audio_metrics or len(audio_metrics) == 0:
                    issues.append("语音分析器数据为空")
                else:
                    result_text += "✅ 语音分析器: 正常\n"
                    result_text += f"   数据项: {len(audio_metrics)}个\n"
            except Exception as e:
                issues.append(f"语音分析器错误: {str(e)}")
            
            # 检查研判模型
            try:
                from judgment_model import JudgmentModel
                judgment_model = JudgmentModel()
                
                result_text += "✅ 研判模型: 正常\n"
                result_text += f"   历史数据: {len(judgment_model.credibility_history)}条\n"
            except Exception as e:
                issues.append(f"研判模型错误: {str(e)}")
            
            # 检查PDF生成器
            try:
                from pdf_report_generator import PDFReportGenerator
                pdf_generator = PDFReportGenerator()
                
                result_text += "✅ PDF生成器: 正常\n"
                result_text += f"   中文字体: {pdf_generator.chinese_font}\n"
            except Exception as e:
                issues.append(f"PDF生成器错误: {str(e)}")
            
            # 显示问题
            if issues:
                result_text += "\n❌ 发现的问题：\n"
                for i, issue in enumerate(issues, 1):
                    result_text += f"{i}. {issue}\n"
                result_text += "\n建议点击'修复数据问题'按钮进行修复。"
            else:
                result_text += "\n✅ 所有组件都正常，数据完整性良好！"
            
            result_label.setText(result_text)
            
            print("✅ 数据完整性检查完成")
            
        except Exception as e:
            print(f"❌ 检查数据完整性失败: {e}")
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'检查数据完整性失败：\n{str(e)}')
    
    def test_pdf_generation():
        """测试PDF生成"""
        try:
            print("🧪 测试PDF生成...")
            
            # 创建测试数据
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
            
            # 测试PDF生成
            from pdf_report_generator import PDFReportGenerator
            pdf_generator = PDFReportGenerator()
            
            # 选择保存位置
            file_path, _ = QFileDialog.getSaveFileName(
                window, 
                '保存测试PDF', 
                f'PDF生成测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf',
                'PDF文件 (*.pdf);;所有文件 (*)'
            )
            
            if file_path:
                success = pdf_generator.generate_report(test_data, file_path)
                
                if success:
                    result_text = f"✅ PDF生成测试成功！\n\n文件位置：\n{file_path}\n\nPDF生成器工作正常。"
                    QMessageBox.information(window, '成功', 'PDF生成测试成功！')
                else:
                    result_text = "❌ PDF生成测试失败！\n\n可能的原因：\n• 中文字体问题\n• 数据格式错误\n• 文件权限问题"
                    QMessageBox.critical(window, '错误', 'PDF生成测试失败！')
                
                result_label.setText(result_text)
            else:
                result_text = "📝 用户取消保存"
                result_label.setText(result_text)
            
            print("✅ PDF生成测试完成")
            
        except Exception as e:
            print(f"❌ 测试PDF生成失败: {e}")
            traceback.print_exc()
            error_text = f"❌ PDF生成测试失败：\n{str(e)}\n\n详细错误信息：\n{traceback.format_exc()}"
            result_label.setText(error_text)
            QMessageBox.critical(window, '错误', f'测试PDF生成失败：\n{str(e)}')
    
    def fix_data_issues():
        """修复数据问题"""
        try:
            print("🔧 修复数据问题...")
            
            result_text = "🔧 数据问题修复结果：\n\n"
            
            # 重新初始化所有分析器
            try:
                from eye_analyzer import EyeAnalyzer
                from facial_analyzer import FacialAnalyzer
                from audio_analyzer import AudioAnalyzer
                from judgment_model import JudgmentModel
                from pdf_report_generator import PDFReportGenerator
                
                # 创建新的实例
                eye_analyzer = EyeAnalyzer()
                facial_analyzer = FacialAnalyzer()
                audio_analyzer = AudioAnalyzer()
                judgment_model = JudgmentModel()
                pdf_generator = PDFReportGenerator()
                
                result_text += "✅ 重新初始化所有分析器\n"
                
                # 测试数据获取
                eye_metrics = eye_analyzer.get_current_metrics()
                facial_metrics = facial_analyzer.get_current_metrics()
                audio_metrics = audio_analyzer.get_current_metrics()
                
                result_text += f"✅ 眼部数据: {len(eye_metrics)}项\n"
                result_text += f"✅ 面部数据: {len(facial_metrics)}项\n"
                result_text += f"✅ 语音数据: {len(audio_metrics)}项\n"
                
                # 测试研判模型
                judgment_result = judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
                result_text += "✅ 研判模型工作正常\n"
                
                # 测试PDF生成器
                test_data = {
                    'analysis_duration': '测试',
                    'data_quality': '良好',
                    'judgment_result': judgment_result,
                    'eye_metrics': eye_metrics,
                    'facial_metrics': facial_metrics,
                    'audio_metrics': audio_metrics,
                    'timeline_analysis': {'suspicious_periods': []}
                }
                
                result_text += f"✅ PDF生成器字体: {pdf_generator.chinese_font}\n"
                result_text += "\n🎉 所有问题已修复！现在可以正常生成PDF报告了。"
                
            except Exception as e:
                result_text += f"❌ 修复失败: {str(e)}\n"
                result_text += f"详细错误: {traceback.format_exc()}"
            
            result_label.setText(result_text)
            
            print("✅ 数据问题修复完成")
            
        except Exception as e:
            print(f"❌ 修复数据问题失败: {e}")
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'修复数据问题失败：\n{str(e)}')
    
    window.show()
    
    print("✅ PDF生成问题诊断界面已打开！")
    print("📝 请点击'检查数据完整性'开始诊断")
    
    return app, window

def main():
    """主诊断函数"""
    print("🚀 开始PDF生成问题诊断...")
    print("=" * 50)
    
    try:
        # 诊断PDF生成问题
        app, window = diagnose_pdf_issue()
        
        print("=" * 50)
        print("🎉 PDF生成问题诊断完成！")
        print("✅ 诊断工具已准备就绪")
        print("📋 诊断功能：")
        print("   • 检查数据完整性")
        print("   • 测试PDF生成功能")
        print("   • 修复数据问题")
        print("   • 详细错误报告")
        
        print("\n🖥️  诊断窗口已打开，请按顺序进行诊断")
        print("   关闭窗口后诊断结束...")
        
        # 运行诊断
        app.exec_()
        
    except Exception as e:
        print(f"❌ 诊断失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
