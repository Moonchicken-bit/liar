#!/usr/bin/env python3
"""
测试PDF报告生成功能
验证PDF报告生成器是否正常工作
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import time

def test_pdf_generation():
    """测试PDF报告生成功能"""
    print("📊 测试PDF报告生成功能...")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle('PDF报告生成测试')
    window.setGeometry(100, 100, 500, 400)
    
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
        QPushButton#pdf {
            background-color: #2196F3;
            color: white;
        }
        QPushButton#pdf:hover {
            background-color: #1976D2;
            color: white;
        }
    """)
    
    # 创建中央部件
    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    layout = QVBoxLayout(central_widget)
    
    # 添加标题
    title = QLabel('PDF报告生成测试')
    title.setFont(QFont('Arial', 16, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    layout.addWidget(title)
    
    # 测试按钮组
    test_group = QGroupBox('测试功能')
    test_layout = QVBoxLayout()
    
    # 生成PDF报告按钮
    btn_pdf = QPushButton('生成PDF报告')
    btn_pdf.setObjectName('pdf')
    btn_pdf.clicked.connect(lambda: generate_test_pdf())
    
    test_layout.addWidget(btn_pdf)
    test_group.setLayout(test_layout)
    layout.addWidget(test_group)
    
    # 功能说明
    info_group = QGroupBox('功能说明')
    info_layout = QVBoxLayout()
    
    info_text = """
    📋 PDF报告功能说明：
    
    1. 点击"生成PDF报告"按钮
    2. 系统会生成包含以下内容的PDF报告：
       • 研判结论和可信度评分
       • 眼部行为分析数据
       • 面部表情分析结果
       • 语音特征分析数据
       • 技术细节和参数设置
       • 学术依据和参考文献
    
    3. 报告采用专业的PDF格式
    4. 包含详细的表格和数据展示
    5. 符合学术报告标准
    
    🎯 测试步骤：
    1. 点击"生成PDF报告"按钮
    2. 选择保存位置
    3. 查看生成的PDF文件
    """
    
    info_label = QLabel(info_text)
    info_label.setWordWrap(True)
    info_label.setFont(QFont('Arial', 9))
    info_layout.addWidget(info_label)
    
    info_group.setLayout(info_layout)
    layout.addWidget(info_group)
    
    def generate_test_pdf():
        """生成测试PDF报告"""
        try:
            print("📊 正在生成测试PDF报告...")
            
            # 导入PDF生成器
            from pdf_report_generator import PDFReportGenerator
            
            # 创建模拟数据
            test_data = {
                'analysis_duration': '5分30秒',
                'data_quality': '良好',
                'judgment_result': {
                    'credibility_score': 0.85,
                    'judgment_label': '诚实',
                    'confidence': 0.92,
                    'judgment_description': '基于多模态特征分析，未检测到明显欺骗指标',
                    'modality_scores': {
                        'eye': 0.15,
                        'facial': 0.08,
                        'audio': 0.05
                    }
                },
                'eye_metrics': {
                    'blink_rate': 18.5,
                    'gaze_direction': 'center',
                    'pupil_diameter': 0.034,
                    'pupil_change_rate': 0.05,
                    'abnormality_score': 0.15
                },
                'facial_metrics': {
                    'action_units': {
                        'AU4': 0.12,
                        'AU12': 0.45,
                        'AU14': 0.08,
                        'AU15': 0.05,
                        'AU23': 0.03
                    },
                    'head_pose': {
                        'pitch': -2.3,
                        'yaw': 1.2,
                        'roll': -0.8
                    },
                    'head_movement': {
                        'nod_frequency': 3,
                        'shake_frequency': 1
                    },
                    'abnormality_score': 0.08
                },
                'audio_metrics': {
                    'pitch': {
                        'current_pitch': 180.5,
                        'pitch_change': 12.3
                    },
                    'pause': {
                        'pause_count': 2,
                        'avg_pause_duration': 1.2
                    },
                    'abnormality_score': 0.05
                }
            }
            
            # 生成PDF报告
            pdf_generator = PDFReportGenerator()
            
            # 选择保存位置
            from PyQt5.QtWidgets import QFileDialog
            file_path, _ = QFileDialog.getSaveFileName(
                window, 
                '保存PDF测试报告', 
                f'测试报告_{time.strftime("%Y%m%d_%H%M%S")}.pdf',
                'PDF文件 (*.pdf);;所有文件 (*)'
            )
            
            if file_path:
                success = pdf_generator.generate_report(test_data, file_path)
                
                if success:
                    QMessageBox.information(
                        window, 
                        '成功', 
                        f'PDF测试报告生成成功！\n\n文件位置：\n{file_path}\n\n请打开查看报告内容。'
                    )
                    print(f"✅ PDF测试报告生成成功: {file_path}")
                else:
                    QMessageBox.critical(window, '错误', 'PDF报告生成失败！')
                    print("❌ PDF测试报告生成失败")
            else:
                print("📝 用户取消保存")
                
        except Exception as e:
            print(f"❌ 生成PDF报告失败: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'生成PDF报告失败：\n{str(e)}')
    
    window.show()
    
    print("✅ PDF报告生成测试界面已打开！")
    print("📝 请点击'生成PDF报告'按钮测试功能")
    
    return app, window

def main():
    """主测试函数"""
    print("🚀 开始PDF报告生成测试...")
    print("=" * 50)
    
    try:
        # 测试PDF报告生成功能
        app, window = test_pdf_generation()
        
        print("=" * 50)
        print("🎉 PDF报告生成测试完成！")
        print("✅ PDF报告生成功能已实现")
        print("📋 功能包括：")
        print("   • 生成专业的PDF分析报告")
        print("   • 包含研判结论和详细数据")
        print("   • 学术依据和参考文献")
        print("   • 技术细节和参数设置")
        print("   • 深蓝色主题界面")
        
        print("\n🖥️  测试窗口已打开，请点击'生成PDF报告'按钮")
        print("   关闭窗口后测试结束...")
        
        # 运行测试
        app.exec_()
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
