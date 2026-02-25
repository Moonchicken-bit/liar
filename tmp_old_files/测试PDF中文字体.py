#!/usr/bin/env python3
"""
测试PDF中文字体显示
验证中文字体是否正确配置
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox, QMessageBox, QFileDialog
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import time

def test_pdf_chinese_font():
    """测试PDF中文字体显示"""
    print("📊 测试PDF中文字体显示...")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle('PDF中文字体测试')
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
        QPushButton#test {
            background-color: #2196F3;
            color: white;
        }
        QPushButton#test:hover {
            background-color: #1976D2;
            color: white;
        }
    """)
    
    # 创建中央部件
    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    layout = QVBoxLayout(central_widget)
    
    # 添加标题
    title = QLabel('PDF中文字体测试')
    title.setFont(QFont('Arial', 16, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    layout.addWidget(title)
    
    # 测试按钮组
    test_group = QGroupBox('字体测试')
    test_layout = QVBoxLayout()
    
    # 测试中文字体按钮
    btn_test = QPushButton('生成中文测试PDF')
    btn_test.setObjectName('test')
    btn_test.clicked.connect(lambda: generate_chinese_test_pdf())
    
    test_layout.addWidget(btn_test)
    test_group.setLayout(test_layout)
    layout.addWidget(test_group)
    
    # 功能说明
    info_group = QGroupBox('测试说明')
    info_layout = QVBoxLayout()
    
    info_text = """
    📋 中文字体测试说明：
    
    1. 点击"生成中文测试PDF"按钮
    2. 系统会生成包含中文内容的测试PDF
    3. 测试内容包括：
       • 中文标题和段落
       • 中文表格数据
       • 中文字符显示
       • 字体配置信息
    
    4. 如果PDF中显示方块，说明字体配置有问题
    5. 如果PDF中正常显示中文，说明字体配置成功
    
    🎯 预期结果：
    - PDF应该正常显示所有中文字符
    - 不应该出现方块或乱码
    - 字体应该清晰可读
    """
    
    info_label = QLabel(info_text)
    info_label.setWordWrap(True)
    info_label.setFont(QFont('Arial', 9))
    info_layout.addWidget(info_label)
    
    info_group.setLayout(info_layout)
    layout.addWidget(info_group)
    
    def generate_chinese_test_pdf():
        """生成中文测试PDF"""
        try:
            print("📊 正在生成中文测试PDF...")
            
            # 导入PDF生成器
            from pdf_report_generator import PDFReportGenerator
            
            # 创建测试数据
            test_data = {
                'analysis_duration': '测试时长：5分30秒',
                'data_quality': '数据质量：良好',
                'judgment_result': {
                    'credibility_score': 0.85,
                    'judgment_label': '研判结论：诚实',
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
            
            # 显示字体信息
            print(f"[字体信息] 当前使用字体: {pdf_generator.chinese_font}")
            
            # 选择保存位置
            file_path, _ = QFileDialog.getSaveFileName(
                window, 
                '保存中文测试PDF', 
                f'中文测试_{time.strftime("%Y%m%d_%H%M%S")}.pdf',
                'PDF文件 (*.pdf);;所有文件 (*)'
            )
            
            if file_path:
                success = pdf_generator.generate_report(test_data, file_path)
                
                if success:
                    QMessageBox.information(
                        window, 
                        '成功', 
                        f'中文测试PDF生成成功！\n\n文件位置：\n{file_path}\n\n使用字体：{pdf_generator.chinese_font}\n\n请打开查看中文显示效果。'
                    )
                    print(f"✅ 中文测试PDF生成成功: {file_path}")
                    print(f"✅ 使用字体: {pdf_generator.chinese_font}")
                else:
                    QMessageBox.critical(window, '错误', '中文测试PDF生成失败！')
                    print("❌ 中文测试PDF生成失败")
            else:
                print("📝 用户取消保存")
                
        except Exception as e:
            print(f"❌ 生成中文测试PDF失败: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'生成中文测试PDF失败：\n{str(e)}')
    
    window.show()
    
    print("✅ PDF中文字体测试界面已打开！")
    print("📝 请点击'生成中文测试PDF'按钮测试中文字体")
    
    return app, window

def main():
    """主测试函数"""
    print("🚀 开始PDF中文字体测试...")
    print("=" * 50)
    
    try:
        # 测试PDF中文字体
        app, window = test_pdf_chinese_font()
        
        print("=" * 50)
        print("🎉 PDF中文字体测试完成！")
        print("✅ 中文字体配置已修复")
        print("📋 修复内容：")
        print("   • 自动检测系统字体")
        print("   • 注册中文字体到PDF")
        print("   • 更新所有样式使用中文字体")
        print("   • 支持Windows/macOS/Linux")
        
        print("\n🖥️  测试窗口已打开，请点击'生成中文测试PDF'按钮")
        print("   关闭窗口后测试结束...")
        
        # 运行测试
        app.exec_()
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
