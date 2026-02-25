#!/usr/bin/env python3
"""
带详细日志的GUI
添加详细的调试日志来帮助诊断问题
"""

import sys
import os
import time
import logging
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 设置日志
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('gui_debug.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

def create_debug_gui():
    """创建带详细日志的GUI"""
    print("🔧 创建带详细日志的GUI...")
    
    try:
        from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QPushButton, QLabel, QTextEdit, QFileDialog, QMessageBox
        from PyQt5.QtCore import QTimer
        from PyQt5.QtGui import QFont
        
        class DebugLieDetectionGUI(QMainWindow):
            def __init__(self):
                super().__init__()
                self.setWindowTitle('多模态撒谎研判实时分析系统 - 调试版')
                self.setGeometry(100, 100, 1200, 800)
                
                # 设置样式
                self.setStyleSheet("""
                    QMainWindow {
                        background-color: #1e3a8a;
                        color: #ffffff;
                    }
                    QPushButton {
                        background-color: #3b82f6;
                        color: white;
                        border: none;
                        padding: 10px 20px;
                        border-radius: 5px;
                        font-size: 14px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #2563eb;
                    }
                    QPushButton:pressed {
                        background-color: #1d4ed8;
                    }
                    QPushButton#start {
                        background-color: #10b981;
                    }
                    QPushButton#stop {
                        background-color: #ef4444;
                    }
                    QPushButton#reset {
                        background-color: #6b7280;
                    }
                    QPushButton#report {
                        background-color: #8b5cf6;
                    }
                    QLabel {
                        color: #ffffff;
                        font-size: 12px;
                    }
                    QTextEdit {
                        background-color: #1f2937;
                        color: #ffffff;
                        border: 1px solid #374151;
                        border-radius: 5px;
                        padding: 10px;
                    }
                """)
                
                self.init_ui()
                self.init_analyzers()
                
                # 分析状态
                self.is_analyzing = False
                self.start_time = None
                
            def init_ui(self):
                """初始化UI"""
                central_widget = QWidget()
                self.setCentralWidget(central_widget)
                
                layout = QVBoxLayout()
                central_widget.setLayout(layout)
                
                # 标题
                title = QLabel('多模态撒谎研判实时分析系统 - 调试版')
                title.setFont(QFont('Microsoft YaHei', 16, QFont.Bold))
                title.setStyleSheet("color: #ffffff; margin: 10px;")
                layout.addWidget(title)
                
                # 控制按钮
                button_layout = QHBoxLayout()
                
                self.btn_start = QPushButton('开始分析')
                self.btn_start.setObjectName('start')
                self.btn_start.clicked.connect(self.start_analysis)
                
                self.btn_stop = QPushButton('停止分析')
                self.btn_stop.setObjectName('stop')
                self.btn_stop.clicked.connect(self.stop_analysis)
                
                self.btn_reset = QPushButton('重置')
                self.btn_reset.setObjectName('reset')
                self.btn_reset.clicked.connect(self.reset_analysis)
                
                self.btn_report = QPushButton('生成报告')
                self.btn_report.setObjectName('report')
                self.btn_report.clicked.connect(self.generate_report)
                
                button_layout.addWidget(self.btn_start)
                button_layout.addWidget(self.btn_stop)
                button_layout.addWidget(self.btn_reset)
                button_layout.addWidget(self.btn_report)
                
                layout.addLayout(button_layout)
                
                # 状态显示
                self.status_label = QLabel('系统就绪')
                self.status_label.setStyleSheet("color: #10b981; font-size: 14px; margin: 10px;")
                layout.addWidget(self.status_label)
                
                # 日志显示
                self.log_text = QTextEdit()
                self.log_text.setMaximumHeight(200)
                self.log_text.setPlaceholderText('系统日志将显示在这里...')
                layout.addWidget(self.log_text)
                
            def init_analyzers(self):
                """初始化分析器"""
                try:
                    from eye_analyzer import EyeAnalyzer
                    from facial_analyzer import FacialAnalyzer
                    from audio_analyzer import AudioAnalyzer
                    from judgment_model import JudgmentModel
                    from pdf_report_generator import PDFReportGenerator
                    
                    self.eye_analyzer = EyeAnalyzer()
                    self.facial_analyzer = FacialAnalyzer()
                    self.audio_analyzer = AudioAnalyzer()
                    self.judgment_model = JudgmentModel()
                    self.pdf_generator = PDFReportGenerator()
                    
                    self.log_message("✅ 分析器初始化成功")
                    logging.info("分析器初始化成功")
                    
                except Exception as e:
                    self.log_message(f"❌ 分析器初始化失败: {e}")
                    logging.error(f"分析器初始化失败: {e}")
                    import traceback
                    traceback.print_exc()
            
            def log_message(self, message):
                """记录日志消息"""
                timestamp = time.strftime("%H:%M:%S")
                self.log_text.append(f"[{timestamp}] {message}")
                print(f"[{timestamp}] {message}")
                logging.info(message)
            
            def start_analysis(self):
                """开始分析"""
                self.log_message("🚀 开始分析")
                logging.info("开始分析")
                
                self.is_analyzing = True
                self.start_time = time.time()
                self.status_label.setText('分析中...')
                self.status_label.setStyleSheet("color: #10b981; font-size: 14px; margin: 10px;")
                
                # 模拟一些分析数据
                self.eye_analyzer.current_metrics = {
                    'blink_rate': 20.0,
                    'gaze_direction': 'center',
                    'pupil_diameter': 0.035,
                    'pupil_change_rate': 0.05,
                    'abnormality_score': 0.2
                }
                
                self.facial_analyzer.current_metrics = {
                    'action_units': {'AU4': 0.1, 'AU12': 0.3, 'AU14': 0.2, 'AU15': 0.1, 'AU23': 0.15},
                    'head_pose': {'pitch': 0.5, 'yaw': 0.2, 'roll': -0.1},
                    'head_movement': {'nod_frequency': 2, 'shake_frequency': 1},
                    'abnormality_score': 0.15
                }
                
                self.audio_analyzer.current_metrics = {
                    'pitch': {'current_pitch': 180.5, 'pitch_change': 5.2},
                    'pause': {'pause_count': 3, 'avg_pause_duration': 1.2},
                    'abnormality_score': 0.1
                }
                
                self.log_message("📊 分析数据已设置")
                logging.info("分析数据已设置")
            
            def stop_analysis(self):
                """停止分析"""
                self.log_message("⏹️ 停止分析")
                logging.info("停止分析")
                
                self.is_analyzing = False
                self.status_label.setText('分析已停止')
                self.status_label.setStyleSheet("color: #ef4444; font-size: 14px; margin: 10px;")
            
            def reset_analysis(self):
                """重置分析"""
                self.log_message("🔄 重置分析")
                logging.info("重置分析")
                
                self.is_analyzing = False
                self.start_time = None
                self.status_label.setText('系统就绪')
                self.status_label.setStyleSheet("color: #10b981; font-size: 14px; margin: 10px;")
                self.log_text.clear()
            
            def generate_report(self):
                """生成报告 - 带详细日志"""
                self.log_message("📄 开始生成PDF报告...")
                logging.info("开始生成PDF报告")
                
                try:
                    # 检查分析状态
                    self.log_message("🔍 检查分析状态...")
                    if self.is_analyzing:
                        self.log_message("❌ 仍在分析状态")
                        logging.warning("仍在分析状态")
                        QMessageBox.warning(self, '警告', '请先停止分析再生成报告！')
                        return
                    
                    if not self.start_time:
                        self.log_message("❌ 没有开始时间")
                        logging.warning("没有开始时间")
                        QMessageBox.warning(self, '警告', '请先进行分析再生成报告！')
                        return
                    
                    self.log_message("✅ 分析状态检查通过")
                    logging.info("分析状态检查通过")
                    
                    # 计算分析时长
                    self.log_message("⏱️ 计算分析时长...")
                    analysis_duration = "未知"
                    if self.start_time:
                        duration_seconds = time.time() - self.start_time
                        minutes = int(duration_seconds // 60)
                        seconds = int(duration_seconds % 60)
                        analysis_duration = f"{minutes}分{seconds}秒"
                        self.log_message(f"   分析时长: {analysis_duration}")
                        logging.info(f"分析时长: {analysis_duration}")
                    
                    # 获取分析数据
                    self.log_message("📊 获取分析数据...")
                    
                    eye_metrics = self.eye_analyzer.get_current_metrics()
                    self.log_message(f"   眼部数据: {len(eye_metrics) if eye_metrics else 0}项")
                    if not eye_metrics:
                        self.log_message("   ⚠️ 眼部数据为空，使用默认值")
                        logging.warning("眼部数据为空，使用默认值")
                        eye_metrics = {
                            'blink_rate': 0,
                            'gaze_direction': 'center',
                            'pupil_diameter': 0.035,
                            'pupil_change_rate': 0,
                            'abnormality_score': 0
                        }
                    
                    facial_metrics = self.facial_analyzer.get_current_metrics()
                    self.log_message(f"   面部数据: {len(facial_metrics) if facial_metrics else 0}项")
                    if not facial_metrics:
                        self.log_message("   ⚠️ 面部数据为空，使用默认值")
                        logging.warning("面部数据为空，使用默认值")
                        facial_metrics = {
                            'action_units': {'AU4': 0, 'AU12': 0, 'AU14': 0, 'AU15': 0, 'AU23': 0},
                            'head_pose': {'pitch': 0, 'yaw': 0, 'roll': 0},
                            'head_movement': {'nod_frequency': 0, 'shake_frequency': 0},
                            'abnormality_score': 0
                        }
                    
                    audio_metrics = self.audio_analyzer.get_current_metrics()
                    self.log_message(f"   语音数据: {len(audio_metrics) if audio_metrics else 0}项")
                    if not audio_metrics:
                        self.log_message("   ⚠️ 语音数据为空，使用默认值")
                        logging.warning("语音数据为空，使用默认值")
                        audio_metrics = {
                            'pitch': {'current_pitch': 0, 'pitch_change': 0},
                            'pause': {'pause_count': 0, 'avg_pause_duration': 0},
                            'abnormality_score': 0
                        }
                    
                    self.log_message("✅ 分析数据获取完成")
                    logging.info("分析数据获取完成")
                    
                    # 计算研判结果
                    self.log_message("🧠 计算研判结果...")
                    judgment_result = self.judgment_model.update_judgment(eye_metrics, facial_metrics, audio_metrics)
                    if not judgment_result:
                        self.log_message("   ⚠️ 研判结果为空，使用默认值")
                        logging.warning("研判结果为空，使用默认值")
                        judgment_result = {
                            'credibility_score': 0.5,
                            'judgment_label': '未知',
                            'confidence': 0.5,
                            'judgment_description': '数据不足，无法进行准确研判',
                            'modality_scores': {'eye': 0.5, 'facial': 0.5, 'audio': 0.5}
                        }
                    
                    self.log_message("✅ 研判结果计算完成")
                    logging.info("研判结果计算完成")
                    
                    # 获取时间段分析数据
                    self.log_message("⏰ 获取时间段分析数据...")
                    timeline_analysis = self.judgment_model.get_timeline_analysis()
                    if not timeline_analysis:
                        self.log_message("   ⚠️ 时间段分析数据为空，使用默认值")
                        logging.warning("时间段分析数据为空，使用默认值")
                        timeline_analysis = {
                            'suspicious_periods': [],
                            'total_periods': 0,
                            'high_severity_periods': [],
                            'medium_severity_periods': [],
                            'low_severity_periods': []
                        }
                    
                    self.log_message("✅ 时间段分析数据获取完成")
                    logging.info("时间段分析数据获取完成")
                    
                    # 准备PDF数据
                    self.log_message("📋 准备PDF数据...")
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
                    
                    self.log_message("✅ PDF数据准备完成")
                    logging.info("PDF数据准备完成")
                    
                    # 验证数据完整性
                    self.log_message("🔍 验证数据完整性...")
                    required_keys = ['analysis_duration', 'data_quality', 'judgment_result', 
                                   'eye_metrics', 'facial_metrics', 'audio_metrics', 'timeline_analysis']
                    
                    for key in required_keys:
                        if key not in pdf_data:
                            self.log_message(f"   ❌ 缺少必要的数据字段: {key}")
                            logging.error(f"缺少必要的数据字段: {key}")
                            QMessageBox.critical(self, '错误', f'缺少必要的数据字段: {key}')
                            return
                        if pdf_data[key] is None:
                            self.log_message(f"   ❌ 数据字段为空: {key}")
                            logging.error(f"数据字段为空: {key}")
                            QMessageBox.critical(self, '错误', f'数据字段为空: {key}')
                            return
                        self.log_message(f"   ✅ {key}: 正常")
                    
                    self.log_message("✅ 数据完整性验证通过")
                    logging.info("数据完整性验证通过")
                    
                    # 选择保存位置
                    self.log_message("📁 选择保存位置...")
                    default_path = os.path.expanduser("~/Desktop")
                    if not os.path.exists(default_path):
                        default_path = os.getcwd()
                    
                    self.log_message(f"   默认路径: {default_path}")
                    self.log_message(f"   路径存在: {os.path.exists(default_path)}")
                    self.log_message(f"   路径可写: {os.access(default_path, os.W_OK)}")
                    
                    logging.info(f"默认路径: {default_path}")
                    logging.info(f"路径存在: {os.path.exists(default_path)}")
                    logging.info(f"路径可写: {os.access(default_path, os.W_OK)}")
                    
                    # 选择保存位置
                    file_path, _ = QFileDialog.getSaveFileName(
                        self, 
                        '保存PDF分析报告', 
                        os.path.join(default_path, f'撒谎分析报告_{time.strftime("%Y%m%d_%H%M%S")}.pdf'),
                        'PDF文件 (*.pdf);;所有文件 (*)'
                    )
                    
                    self.log_message(f"   选择的文件路径: {file_path}")
                    logging.info(f"选择的文件路径: {file_path}")
                    
                    if not file_path:
                        self.log_message("❌ 用户取消保存")
                        logging.info("用户取消保存")
                        QMessageBox.information(self, '信息', '已取消保存')
                        return
                    
                    self.log_message("✅ 文件路径选择完成")
                    logging.info("文件路径选择完成")
                    
                    # 生成PDF报告
                    self.log_message("📄 生成PDF报告...")
                    self.log_message(f"   输出路径: {file_path}")
                    logging.info(f"开始生成PDF: {file_path}")
                    
                    success = self.pdf_generator.generate_report(pdf_data, file_path)
                    
                    if success:
                        self.log_message("✅ PDF报告生成成功！")
                        logging.info("PDF报告生成成功")
                        QMessageBox.information(
                            self, 
                            '成功', 
                            f'PDF分析报告已生成！\n\n文件位置：\n{file_path}\n\n报告包含：\n• 研判结论和可信度评分\n• 眼部行为分析数据\n• 面部表情分析结果\n• 语音特征分析数据\n• 学术依据和参考文献'
                        )
                    else:
                        self.log_message("❌ PDF报告生成失败")
                        logging.error("PDF报告生成失败")
                        QMessageBox.critical(self, '错误', 'PDF报告生成失败，请检查数据完整性！')
                    
                except Exception as e:
                    self.log_message(f"❌ 生成PDF报告时发生错误: {e}")
                    logging.error(f"生成PDF报告时发生错误: {e}")
                    import traceback
                    traceback.print_exc()
                    logging.error(traceback.format_exc())
                    QMessageBox.critical(self, '错误', f'生成PDF报告失败：\n{str(e)}')
        
        return DebugLieDetectionGUI
        
    except Exception as e:
        print(f"❌ 创建调试GUI失败: {e}")
        logging.error(f"创建调试GUI失败: {e}")
        import traceback
        traceback.print_exc()
        return None

def main():
    """主函数"""
    print("🚀 启动带详细日志的GUI...")
    print("=" * 60)
    
    try:
        from PyQt5.QtWidgets import QApplication
        
        app = QApplication(sys.argv)
        app.setStyle('Fusion')
        
        # 创建调试GUI类
        DebugGUI = create_debug_gui()
        
        if DebugGUI:
            # 创建GUI实例
            window = DebugGUI()
            window.show()
            
            print("✅ 调试版GUI启动成功！")
            print("💡 这个版本包含详细的日志记录")
            print("💡 日志文件: gui_debug.log")
            print("💡 请按照以下步骤测试：")
            print("   1. 点击'开始分析'")
            print("   2. 等待几秒钟")
            print("   3. 点击'停止分析'")
            print("   4. 点击'生成报告'")
            print("   5. 查看日志输出和gui_debug.log文件")
            
            app.exec_()
        else:
            print("❌ 调试版GUI创建失败！")
            
    except Exception as e:
        print(f"❌ 启动调试GUI失败: {e}")
        logging.error(f"启动调试GUI失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
