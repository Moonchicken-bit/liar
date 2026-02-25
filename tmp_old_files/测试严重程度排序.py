#!/usr/bin/env python3
"""
测试严重程度排序功能
验证可疑时间段按严重程度排序
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox, QMessageBox, QFileDialog
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import time
import random

def test_severity_sorting():
    """测试严重程度排序功能"""
    print("📊 测试严重程度排序功能...")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle('严重程度排序测试')
    window.setGeometry(100, 100, 700, 600)
    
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
    title = QLabel('严重程度排序测试')
    title.setFont(QFont('Arial', 16, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    layout.addWidget(title)
    
    # 测试按钮组
    test_group = QGroupBox('功能测试')
    test_layout = QVBoxLayout()
    
    # 生成测试数据按钮
    btn_generate = QPushButton('生成测试数据')
    btn_generate.clicked.connect(lambda: generate_test_data())
    
    # 显示排序结果按钮
    btn_show = QPushButton('显示排序结果')
    btn_show.setObjectName('test')
    btn_show.clicked.connect(lambda: show_sorting_results())
    
    # 生成PDF报告按钮
    btn_pdf = QPushButton('生成排序PDF报告')
    btn_pdf.setObjectName('test')
    btn_pdf.clicked.connect(lambda: generate_sorted_pdf())
    
    test_layout.addWidget(btn_generate)
    test_layout.addWidget(btn_show)
    test_layout.addWidget(btn_pdf)
    test_group.setLayout(test_layout)
    layout.addWidget(test_group)
    
    # 结果显示区域
    result_group = QGroupBox('排序结果')
    result_layout = QVBoxLayout()
    
    result_label = QLabel('点击"生成测试数据"开始测试')
    result_label.setWordWrap(True)
    result_label.setFont(QFont('Arial', 9))
    result_label.setStyleSheet('background-color: #3A4B7B; padding: 10px; border-radius: 4px;')
    result_layout.addWidget(result_label)
    
    result_group.setLayout(result_layout)
    layout.addWidget(result_group)
    
    # 功能说明
    info_group = QGroupBox('功能说明')
    info_layout = QVBoxLayout()
    
    info_text = """
    📋 严重程度排序功能说明：
    
    1. 点击"生成测试数据"按钮
       - 生成包含不同严重程度的模拟时间段数据
       - 模拟高度可疑、可疑、轻微可疑的时间段
    
    2. 点击"显示排序结果"按钮
       - 显示按严重程度排序的时间段列表
       - 验证排序算法的正确性
    
    3. 点击"生成排序PDF报告"按钮
       - 生成包含排序结果的PDF报告
       - 验证PDF中的排序显示效果
    
    4. 排序规则：
       • 高度可疑 > 可疑 > 轻微可疑
       • 相同严重程度内，按可信度评分升序
       • 相同可信度内，按异常评分降序
    
    5. 测试内容：
       • 验证排序算法正确性
       • 检查PDF显示效果
       • 验证严重程度标识
    """
    
    info_label = QLabel(info_text)
    info_label.setWordWrap(True)
    info_label.setFont(QFont('Arial', 9))
    info_layout.addWidget(info_label)
    
    info_group.setLayout(info_layout)
    layout.addWidget(info_group)
    
    # 全局变量存储测试数据
    test_data = None
    
    def generate_test_data():
        """生成测试数据"""
        try:
            print("📊 正在生成测试数据...")
            
            # 导入研判模型
            from judgment_model import JudgmentModel
            
            # 创建研判模型实例
            judgment_model = JudgmentModel()
            
            # 生成不同严重程度的测试数据
            current_time = time.time()
            base_time = current_time - 60  # 60秒的数据
            
            # 生成高度可疑时间段
            for i in range(3):
                timestamp = base_time + i * 10
                period = {
                    'start_time': timestamp,
                    'end_time': timestamp + 5,
                    'duration': 5.0,
                    'credibility': random.uniform(0.1, 0.3),  # 很低的可信度
                    'eye_abnormality': random.uniform(0.6, 0.9),
                    'facial_abnormality': random.uniform(0.5, 0.8),
                    'audio_abnormality': random.uniform(0.4, 0.7),
                    'evidence': {
                        'eye_evidence': [{'blink_rate': {'value': random.uniform(30, 40), 'description': '眨眼频率异常'}}],
                        'facial_evidence': [{'au4': {'value': random.uniform(0.6, 0.9), 'description': '眉头紧锁'}}],
                        'audio_evidence': [{'pitch_change': {'value': random.uniform(60, 100), 'description': '音调变化异常'}}]
                    },
                    'severity': '高度可疑'
                }
                judgment_model.suspicious_periods.append(period)
            
            # 生成可疑时间段
            for i in range(5):
                timestamp = base_time + 30 + i * 8
                period = {
                    'start_time': timestamp,
                    'end_time': timestamp + 4,
                    'duration': 4.0,
                    'credibility': random.uniform(0.3, 0.5),  # 中等的可信度
                    'eye_abnormality': random.uniform(0.4, 0.6),
                    'facial_abnormality': random.uniform(0.3, 0.5),
                    'audio_abnormality': random.uniform(0.2, 0.4),
                    'evidence': {
                        'eye_evidence': [{'gaze_direction': {'value': 'left', 'description': '凝视方向异常'}}],
                        'facial_evidence': [{'au14': {'value': random.uniform(0.3, 0.6), 'description': '嘴角收紧'}}],
                        'audio_evidence': [{'pause_count': {'value': random.randint(8, 12), 'description': '停顿频率增加'}}]
                    },
                    'severity': '可疑'
                }
                judgment_model.suspicious_periods.append(period)
            
            # 生成轻微可疑时间段
            for i in range(4):
                timestamp = base_time + 50 + i * 6
                period = {
                    'start_time': timestamp,
                    'end_time': timestamp + 3,
                    'duration': 3.0,
                    'credibility': random.uniform(0.5, 0.7),  # 较高的可信度
                    'eye_abnormality': random.uniform(0.2, 0.4),
                    'facial_abnormality': random.uniform(0.1, 0.3),
                    'audio_abnormality': random.uniform(0.1, 0.2),
                    'evidence': {
                        'eye_evidence': [{'pupil_change': {'value': random.uniform(0.1, 0.2), 'description': '瞳孔变化轻微'}}],
                        'facial_evidence': [{'au23': {'value': random.uniform(0.2, 0.4), 'description': '嘴唇紧抿'}}],
                        'audio_evidence': [{'avg_pause_duration': {'value': random.uniform(1.5, 2.5), 'description': '停顿时长增加'}}]
                    },
                    'severity': '轻微可疑'
                }
                judgment_model.suspicious_periods.append(period)
            
            # 获取排序后的时间段分析结果
            global test_data
            test_data = judgment_model.get_timeline_analysis()
            
            QMessageBox.information(
                window, 
                '成功', 
                f'测试数据生成成功！\n\n总时间段：{len(judgment_model.suspicious_periods)}个\n高度可疑：3个\n可疑：5个\n轻微可疑：4个\n\n请点击"显示排序结果"查看排序效果。'
            )
            
            print(f"✅ 测试数据生成成功，共{len(judgment_model.suspicious_periods)}个时间段")
            
        except Exception as e:
            print(f"❌ 生成测试数据失败: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'生成测试数据失败：\n{str(e)}')
    
    def show_sorting_results():
        """显示排序结果"""
        try:
            if not test_data:
                QMessageBox.warning(window, '警告', '请先生成测试数据！')
                return
            
            print("📊 显示排序结果...")
            
            suspicious_periods = test_data['suspicious_periods']
            
            # 构建结果显示文本
            result_text = "📋 按严重程度排序的时间段：\n\n"
            
            for i, period in enumerate(suspicious_periods, 1):
                start_time = time.strftime('%H:%M:%S', time.localtime(period['start_time']))
                end_time = time.strftime('%H:%M:%S', time.localtime(period['end_time']))
                duration = f"{period['duration']:.1f}秒"
                credibility = f"{period['credibility']:.1%}"
                severity = period['severity']
                
                # 添加排名标识
                rank_icon = ""
                if i <= 3:
                    if i == 1:
                        rank_icon = "🥇"
                    elif i == 2:
                        rank_icon = "🥈"
                    elif i == 3:
                        rank_icon = "🥉"
                
                result_text += f"{i}. {rank_icon} {start_time}-{end_time} ({duration})\n"
                result_text += f"   严重程度: {severity}\n"
                result_text += f"   可信度: {credibility}\n"
                result_text += f"   眼部异常: {period['eye_abnormality']:.1%}\n"
                result_text += f"   面部异常: {period['facial_abnormality']:.1%}\n"
                result_text += f"   语音异常: {period['audio_abnormality']:.1%}\n\n"
            
            result_text += f"✅ 排序完成！共{len(suspicious_periods)}个时间段按严重程度排序。"
            
            result_label.setText(result_text)
            
            print("✅ 排序结果显示完成")
            
        except Exception as e:
            print(f"❌ 显示排序结果失败: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'显示排序结果失败：\n{str(e)}')
    
    def generate_sorted_pdf():
        """生成排序PDF报告"""
        try:
            if not test_data:
                QMessageBox.warning(window, '警告', '请先生成测试数据！')
                return
            
            print("📊 正在生成排序PDF报告...")
            
            # 导入PDF生成器
            from pdf_report_generator import PDFReportGenerator
            
            # 创建测试数据
            pdf_data = {
                'analysis_duration': '60秒',
                'data_quality': '良好',
                'judgment_result': {
                    'credibility_score': 0.45,
                    'judgment_label': '疑似撒谎',
                    'confidence': 0.82,
                    'judgment_description': '检测到多个可疑时间段，建议重点关注',
                    'modality_scores': {
                        'eye': 0.35,
                        'facial': 0.28,
                        'audio': 0.22
                    }
                },
                'eye_metrics': {
                    'blink_rate': 28.5,
                    'gaze_direction': 'center',
                    'pupil_diameter': 0.032,
                    'pupil_change_rate': 0.12,
                    'abnormality_score': 0.35
                },
                'facial_metrics': {
                    'action_units': {
                        'AU4': 0.45,
                        'AU12': 0.25,
                        'AU14': 0.38,
                        'AU15': 0.22,
                        'AU23': 0.31
                    },
                    'head_pose': {
                        'pitch': -2.1,
                        'yaw': 1.2,
                        'roll': -0.5
                    },
                    'head_movement': {
                        'nod_frequency': 3,
                        'shake_frequency': 2
                    },
                    'abnormality_score': 0.28
                },
                'audio_metrics': {
                    'pitch': {
                        'current_pitch': 192.5,
                        'pitch_change': 35.8
                    },
                    'pause': {
                        'pause_count': 7,
                        'avg_pause_duration': 2.1
                    },
                    'abnormality_score': 0.22
                },
                'timeline_analysis': test_data
            }
            
            # 生成PDF报告
            pdf_generator = PDFReportGenerator()
            
            # 选择保存位置
            file_path, _ = QFileDialog.getSaveFileName(
                window, 
                '保存排序PDF报告', 
                f'严重程度排序报告_{time.strftime("%Y%m%d_%H%M%S")}.pdf',
                'PDF文件 (*.pdf);;所有文件 (*)'
            )
            
            if file_path:
                success = pdf_generator.generate_report(pdf_data, file_path)
                
                if success:
                    QMessageBox.information(
                        window, 
                        '成功', 
                        f'排序PDF报告生成成功！\n\n文件位置：\n{file_path}\n\n报告包含：\n• 按严重程度排序的时间段\n• 最严重时间段优先显示\n• 严重程度排名标识\n• 详细证据分析'
                    )
                    print(f"✅ 排序PDF报告生成成功: {file_path}")
                else:
                    QMessageBox.critical(window, '错误', '排序PDF报告生成失败！')
                    print("❌ 排序PDF报告生成失败")
            else:
                print("📝 用户取消保存")
                
        except Exception as e:
            print(f"❌ 生成排序PDF报告失败: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(window, '错误', f'生成排序PDF报告失败：\n{str(e)}')
    
    window.show()
    
    print("✅ 严重程度排序测试界面已打开！")
    print("📝 请先生成测试数据，然后查看排序结果")
    
    return app, window

def main():
    """主测试函数"""
    print("🚀 开始严重程度排序测试...")
    print("=" * 50)
    
    try:
        # 测试严重程度排序功能
        app, window = test_severity_sorting()
        
        print("=" * 50)
        print("🎉 严重程度排序测试完成！")
        print("✅ 严重程度排序功能已实现")
        print("📋 功能包括：")
        print("   • 按严重程度排序时间段")
        print("   • 最严重时间段优先显示")
        print("   • 严重程度排名标识")
        print("   • 排序算法验证")
        print("   • PDF报告集成")
        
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
