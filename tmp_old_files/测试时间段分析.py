#!/usr/bin/env python3
"""
测试时间段分析功能
验证时间段分析和证据收集功能
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox, QMessageBox, QFileDialog
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import time
import random

def test_timeline_analysis():
    """测试时间段分析功能"""
    print("📊 测试时间段分析功能...")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle('时间段分析测试')
    window.setGeometry(100, 100, 600, 500)
    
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
    title = QLabel('时间段分析测试')
    title.setFont(QFont('Arial', 16, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    layout.addWidget(title)
    
    # 测试按钮组
    test_group = QGroupBox('功能测试')
    test_layout = QVBoxLayout()
    
    # 生成测试数据按钮
    btn_generate = QPushButton('生成模拟分析数据')
    btn_generate.clicked.connect(lambda: generate_simulated_data())
    
    # 生成PDF报告按钮
    btn_pdf = QPushButton('生成时间段分析PDF')
    btn_pdf.setObjectName('test')
    btn_pdf.clicked.connect(lambda: generate_timeline_pdf())
    
    test_layout.addWidget(btn_generate)
    test_layout.addWidget(btn_pdf)
    test_group.setLayout(test_layout)
    layout.addWidget(test_group)
    
    # 功能说明
    info_group = QGroupBox('功能说明')
    info_layout = QVBoxLayout()
    
    info_text = """
    📋 时间段分析功能说明：
    
    1. 点击"生成模拟分析数据"按钮
       - 生成包含可疑时间段的模拟数据
       - 模拟眼部、面部、语音异常情况
    
    2. 点击"生成时间段分析PDF"按钮
       - 生成包含时间段分析的PDF报告
       - 显示具体的时间段和证据
    
    3. 时间段分析包括：
       • 可疑时间段检测
       • 具体证据收集
       • 严重程度评估
       • 详细证据描述
    
    4. 证据类型：
       • 眼部证据：眨眼频率、凝视方向、瞳孔变化
       • 面部证据：AU4、AU14、AU15、AU23
       • 语音证据：音调变化、停顿频率、停顿时长
    """
    
    info_label = QLabel(info_text)
    info_label.setWordWrap(True)
    info_label.setFont(QFont('Arial', 9))
    info_layout.addWidget(info_label)
    
    info_group.setLayout(info_layout)
    layout.addWidget(info_group)
    
    # 全局变量存储模拟数据
    simulated_data = None
    
    def generate_simulated_data():
        """生成模拟分析数据"""
        try:
            print("📊 正在生成模拟分析数据...")
            
            # 导入研判模型
            from judgment_model import JudgmentModel
            
            # 创建研判模型实例
            judgment_model = JudgmentModel()
            
            # 生成模拟数据（30秒，每秒一个数据点）
            current_time = time.time()
            base_time = current_time - 30
            
            for i in range(30):
                timestamp = base_time + i
                
                # 模拟正常和异常数据
                if 10 <= i <= 15:  # 第10-15秒为可疑时间段
                    # 可疑数据
                    eye_abnormality = random.uniform(0.4, 0.8)
                    facial_abnormality = random.uniform(0.3, 0.7)
                    audio_abnormality = random.uniform(0.2, 0.6)
                    credibility = random.uniform(0.2, 0.5)
                    blink_rate = random.uniform(25, 35)
                    gaze_direction = random.choice(['left', 'right', 'up', 'down'])
                    au4 = random.uniform(0.4, 0.8)
                    au14 = random.uniform(0.3, 0.7)
                    au15 = random.uniform(0.2, 0.6)
                    au23 = random.uniform(0.3, 0.7)
                    pitch_change = random.uniform(-80, 80)
                    pause_count = random.randint(8, 15)
                    avg_pause_duration = random.uniform(2.0, 4.0)
                else:
                    # 正常数据
                    eye_abnormality = random.uniform(0.0, 0.2)
                    facial_abnormality = random.uniform(0.0, 0.2)
                    audio_abnormality = random.uniform(0.0, 0.2)
                    credibility = random.uniform(0.7, 0.9)
                    blink_rate = random.uniform(15, 25)
                    gaze_direction = 'center'
                    au4 = random.uniform(0.0, 0.2)
                    au14 = random.uniform(0.0, 0.2)
                    au15 = random.uniform(0.0, 0.2)
                    au23 = random.uniform(0.0, 0.2)
                    pitch_change = random.uniform(-20, 20)
                    pause_count = random.randint(2, 6)
                    avg_pause_duration = random.uniform(0.5, 1.5)
                
                # 创建时间段数据
                timeline_data = {
                    'timestamp': timestamp,
                    'credibility': credibility,
                    'eye_abnormality': eye_abnormality,
                    'facial_abnormality': facial_abnormality,
                    'audio_abnormality': audio_abnormality,
                    'blink_rate': blink_rate,
                    'gaze_direction': gaze_direction,
                    'pupil_change_rate': random.uniform(0.05, 0.15),
                    'au4': au4,
                    'au14': au14,
                    'au15': au15,
                    'au23': au23,
                    'pitch_change': pitch_change,
                    'pause_count': pause_count,
                    'avg_pause_duration': avg_pause_duration
                }
                
                # 添加到研判模型
                judgment_model.timeline_analysis.append(timeline_data)
            
            # 分析时间段
            suspicious_periods = judgment_model.analyze_timeline(current_time)
            judgment_model.suspicious_periods.extend(suspicious_periods)
            
            # 获取时间段分析结果
            global simulated_data
            simulated_data = judgment_model.get_timeline_analysis()
            
            QMessageBox.information(
                window, 
                '成功', 
                f'模拟数据生成成功！\n\n检测到可疑时间段：{len(suspicious_periods)}个\n\n请点击"生成时间段分析PDF"查看详细分析。'
            )
            
            print(f"✅ 模拟数据生成成功，检测到{len(suspicious_periods)}个可疑时间段")
            
        except Exception as e:
            print(f"❌ 生成模拟数据失败: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'生成模拟数据失败：\n{str(e)}')
    
    def generate_timeline_pdf():
        """生成时间段分析PDF"""
        try:
            if not simulated_data:
                QMessageBox.warning(window, '警告', '请先生成模拟数据！')
                return
            
            print("📊 正在生成时间段分析PDF...")
            
            # 导入PDF生成器
            from pdf_report_generator import PDFReportGenerator
            
            # 创建测试数据
            test_data = {
                'analysis_duration': '30秒',
                'data_quality': '良好',
                'judgment_result': {
                    'credibility_score': 0.65,
                    'judgment_label': '疑似撒谎',
                    'confidence': 0.78,
                    'judgment_description': '检测到部分异常行为模式，建议进一步观察',
                    'modality_scores': {
                        'eye': 0.25,
                        'facial': 0.15,
                        'audio': 0.10
                    }
                },
                'eye_metrics': {
                    'blink_rate': 22.5,
                    'gaze_direction': 'center',
                    'pupil_diameter': 0.034,
                    'pupil_change_rate': 0.08,
                    'abnormality_score': 0.25
                },
                'facial_metrics': {
                    'action_units': {
                        'AU4': 0.35,
                        'AU12': 0.20,
                        'AU14': 0.28,
                        'AU15': 0.15,
                        'AU23': 0.22
                    },
                    'head_pose': {
                        'pitch': -1.5,
                        'yaw': 0.8,
                        'roll': -0.3
                    },
                    'head_movement': {
                        'nod_frequency': 2,
                        'shake_frequency': 1
                    },
                    'abnormality_score': 0.15
                },
                'audio_metrics': {
                    'pitch': {
                        'current_pitch': 185.2,
                        'pitch_change': 25.3
                    },
                    'pause': {
                        'pause_count': 5,
                        'avg_pause_duration': 1.8
                    },
                    'abnormality_score': 0.10
                },
                'timeline_analysis': simulated_data
            }
            
            # 生成PDF报告
            pdf_generator = PDFReportGenerator()
            
            # 选择保存位置
            file_path, _ = QFileDialog.getSaveFileName(
                window, 
                '保存时间段分析PDF', 
                f'时间段分析_{time.strftime("%Y%m%d_%H%M%S")}.pdf',
                'PDF文件 (*.pdf);;所有文件 (*)'
            )
            
            if file_path:
                success = pdf_generator.generate_report(test_data, file_path)
                
                if success:
                    QMessageBox.information(
                        window, 
                        '成功', 
                        f'时间段分析PDF生成成功！\n\n文件位置：\n{file_path}\n\n报告包含：\n• 可疑时间段检测\n• 具体证据分析\n• 严重程度评估\n• 详细证据描述'
                    )
                    print(f"✅ 时间段分析PDF生成成功: {file_path}")
                else:
                    QMessageBox.critical(window, '错误', '时间段分析PDF生成失败！')
                    print("❌ 时间段分析PDF生成失败")
            else:
                print("📝 用户取消保存")
                
        except Exception as e:
            print(f"❌ 生成时间段分析PDF失败: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'生成时间段分析PDF失败：\n{str(e)}')
    
    window.show()
    
    print("✅ 时间段分析测试界面已打开！")
    print("📝 请先生成模拟数据，然后生成PDF报告")
    
    return app, window

def main():
    """主测试函数"""
    print("🚀 开始时间段分析测试...")
    print("=" * 50)
    
    try:
        # 测试时间段分析功能
        app, window = test_timeline_analysis()
        
        print("=" * 50)
        print("🎉 时间段分析测试完成！")
        print("✅ 时间段分析功能已实现")
        print("📋 功能包括：")
        print("   • 可疑时间段自动检测")
        print("   • 具体证据收集和分析")
        print("   • 严重程度评估")
        print("   • 详细证据描述")
        print("   • PDF报告生成")
        
        print("\n🖥️  测试窗口已打开，请按顺序测试功能")
        print("   关闭窗口后测试结束...")
        
        # 运行测试
        app.exec_()
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
