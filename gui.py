"""
"AI心鉴"心理情绪感知与陈述可信度研判系统GUI模块
使用PyQt5构建图形用户界面
"""

import sys
import os
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QHBoxLayout, QLabel, QPushButton, QGroupBox, 
                            QScrollArea, QStatusBar, QFrame, QGridLayout,
                            QMessageBox, QSplitter, QFileDialog, QTextEdit,
                            QTabWidget, QCheckBox, QProgressBar, QSlider)
from PyQt5.QtCore import QTimer, Qt, pyqtSignal, QThread, QPoint
from PyQt5.QtGui import QImage, QPixmap, QFont, QPainter
import cv2
import numpy as np
import time

import config
from video_processor import VideoProcessor
from eye_analyzer import EyeAnalyzer
from facial_analyzer import FacialAnalyzer
from audio_analyzer import AudioAnalyzer
from body_pose_analyzer import BodyPoseAnalyzer
from judgment_model import JudgmentModel
from visualization import (BlinkRateChart, MouthExpressionChart, 
                          CredibilityChart, ActionUnitsChart, 
                          ModalityScoresChart, PitchChart,
                          GazeDirectionPlot, AudioEnergyChart, 
                          PauseAnalysisChart, AudioAbnormalityChart,
                          BodyPoseAbnormalityChart, BodyLanguageMultiChart,
                          HeartRateChart, HRVChart, RGBSignalChart,
                          HealthRiskGaugeChart, HealthRiskTrendChart, 
                          HealthIndicatorsChart, HealthRiskFactorsChart)
from health_monitor import HealthRiskMonitor
from heart_rate_analyzer import HeartRateAnalyzer
from practical_pdf_generator import PracticalPDFGenerator
from video_analyzer import VideoAnalyzer
from timeline_widget import TimelineWidget
from video_pdf_generator import VideoPDFGenerator
from realtime_alert_system import RealtimeAlertSystem
from sentence_analyzer import SentenceAnalyzer


class VideoAnalysisThread(QThread):
    """视频分析工作线程"""
    
    # 定义信号
    progress_signal = pyqtSignal(int, int)  # 当前帧, 总帧数
    finished_signal = pyqtSignal(bool)  # 是否成功
    error_signal = pyqtSignal(str)  # 错误信息
    
    def __init__(self, video_analyzer):
        super().__init__()
        self.video_analyzer = video_analyzer
        self.is_running = True
    
    def run(self):
        """执行视频分析"""
        try:
            print("[线程] 视频分析线程开始...")
            
            # 定义进度回调
            def progress_callback(current, total):
                if self.is_running:
                    self.progress_signal.emit(current, total)
            
            # 开始分析
            success = self.video_analyzer.analyze_video(progress_callback)
            
            if self.is_running:
                self.finished_signal.emit(success)
            
        except Exception as e:
            print(f"[线程错误] 视频分析线程异常: {e}")
            import traceback
            traceback.print_exc()
            if self.is_running:
                self.error_signal.emit(str(e))
    
    def stop(self):
        """停止分析"""
        self.is_running = False


class LieDetectionGUI(QMainWindow):
    """
    多模态撒谎研判系统GUI主窗口 - 改进版
    """
    
    def __init__(self):
        super().__init__()
        
        # 系统状态
        self.is_analyzing = False
        self.start_time = None
        
        # 画中画状态
        self.pip_swapped = False  # 是否交换了大小画面
        
        # 视频分析状态
        self.video_analyzer = None  # 视频分析器
        self.video_playing = False  # 视频是否正在播放
        self.video_timer = None  # 视频播放计时器
        self.video_analysis_thread = None  # 视频分析线程
        self.is_slider_dragging = False  # 滑块是否正在拖动
        self.last_slider_update_time = 0  # 上次滑块更新时间
        
        # 初始化UI
        self.init_ui()
        
        # 初始化分析器（延迟初始化）
        self.analyzers_initialized = False
        self.init_analyzers()
        
        # 启动视频计时器（性能优化）
        self.video_timer = QTimer()
        self.video_timer.timeout.connect(self.update_video_frame)
        self.video_timer.start(33)  # 30FPS，流畅显示
        
        # 分析计时器（降低频率以提升性能）
        self.analysis_timer = QTimer()
        self.analysis_timer.timeout.connect(self.analyze_current_frame)
        
        # 图表更新计时器（独立更新，降低频率）
        self.chart_update_timer = QTimer()
        self.chart_update_timer.timeout.connect(self.update_charts_only)
        
        # 帧计数器，用于跳帧处理
        self.frame_count = 0
        
        # 实时异常提醒系统
        self.alert_system = RealtimeAlertSystem()
        self.alert_system.alert_signal.connect(self.on_alert)
        
        # 逐句语音分析系统（延迟初始化，在init_analyzers中创建）
        self.sentence_analyzer = None
    
    def init_analyzers(self):
        """延迟初始化分析器 - 改进版（兼容RealSense）"""
        try:
            print("正在初始化分析器...")
            
            # 初始化各模块 - 增加重试机制
            retry_count = 0
            while retry_count < 3:
                try:
                    self.video_processor = VideoProcessor()
                    # 检查是否成功初始化
                    test_frame = None
                    if hasattr(self.video_processor, 'cap') and self.video_processor.cap:
                        ret, test_frame = self.video_processor.cap.read()
                    elif hasattr(self.video_processor, 'pipeline') and self.video_processor.pipeline:
                        try:
                            # 尝试从RealSense读取一帧
                            for _ in range(5):  # 尝试最多5次
                                frames = self.video_processor.pipeline.wait_for_frames(timeout_ms=1000)
                                if frames and frames.get_color_frame():
                                    test_frame = True
                                    break
                                time.sleep(0.2)
                        except:
                            pass
                    
                    if test_frame is not None:
                        print("视频处理器初始化完成，已确认可以读取画面")
                        break
                    else:
                        print(f"视频处理器初始化第{retry_count+1}次尝试未能读取画面，重试...")
                        # 清理资源
                        if hasattr(self.video_processor, 'release'):
                            self.video_processor.release()
                        time.sleep(1)  # 等待1秒再重试
                        retry_count += 1
                except Exception as e:
                    print(f"视频处理器初始化失败: {e}")
                    retry_count += 1
                    time.sleep(1)
            
            if retry_count >= 3:
                print("警告：视频处理器初始化失败3次，尝试强制继续")
                # 强制创建video_processor以避免后续错误
                if not hasattr(self, 'video_processor'):
                    print("强制创建VideoProcessor...")
                    try:
                        self.video_processor = VideoProcessor()
                    except Exception as e:
                        print(f"强制创建也失败: {e}")
            
            # 检查最终摄像头状态
            if hasattr(self, 'video_processor'):
                if hasattr(self.video_processor, 'use_realsense') and self.video_processor.use_realsense:
                    if hasattr(self.video_processor, 'pipeline') and self.video_processor.pipeline:
                        print("[OK] RealSense摄像头已就绪")
                    else:
                        print("[!] RealSense初始化失败，可能已回退到默认摄像头")
                elif hasattr(self.video_processor, 'cap') and self.video_processor.cap:
                    if self.video_processor.cap.isOpened():
                        print("[OK] 默认摄像头已就绪")
                    else:
                        print("[ERROR] 默认摄像头无法打开")
                        # 尝试切换到默认摄像头
                        print("[INFO] 尝试切换到默认摄像头...")
                        try:
                            import config
                            config.CAMERA_TYPE = 'default'
                            self.video_processor = VideoProcessor()
                            if self.video_processor.cap and self.video_processor.cap.isOpened():
                                print("[OK] 已切换到默认摄像头")
                            else:
                                print("[ERROR] 切换后仍然无法打开摄像头")
                        except Exception as e:
                            print(f"[ERROR] 切换摄像头失败: {e}")
                else:
                    print("[ERROR] 未检测到任何可用摄像头")
                    print("[提示] 请检查摄像头是否连接，或尝试使用默认摄像头")
            else:
                print("[ERROR] 视频处理器未创建")
            
            self.eye_analyzer = EyeAnalyzer()
            print("眼部分析器初始化完成")
            
            self.facial_analyzer = FacialAnalyzer()
            print("面部分析器初始化完成")
            
            self.audio_analyzer = AudioAnalyzer()
            print("音频分析器初始化完成")
            
            self.body_pose_analyzer = BodyPoseAnalyzer()
            print("肢体姿态分析器初始化完成")
            
            self.judgment_model = JudgmentModel()
            print("判断模型初始化完成")
            
            # 初始化实用型PDF报告生成器
            self.pdf_generator = PracticalPDFGenerator()
            print("实用型PDF生成器初始化完成")
            
            # 初始化健康风险监测器
            self.health_monitor = HealthRiskMonitor()
            print("健康风险监测器初始化完成")
            
            # 初始化心率分析器
            self.heart_rate_analyzer = HeartRateAnalyzer()
            print("心率分析器初始化完成")
            
            # 初始化音频录制器和语音识别器
            try:
                from audio_recorder_simple import AudioRecorder
                from speech_recognizer_simple import SpeechRecognizer
                
                self.audio_recorder = AudioRecorder()
                print("音频录制器初始化完成")
                
                self.speech_recognizer = SpeechRecognizer()
                print("语音识别器初始化完成")
                
                # 更新语音识别状态显示
                if hasattr(self, 'label_speech_status'):
                    if self.speech_recognizer.use_vosk:
                        self.label_speech_status.setText('语音识别: Vosk (离线) ✓')
                        self.label_speech_status.setStyleSheet('color: #4CAF50; padding: 5px; font-weight: bold;')
                    elif self.speech_recognizer.use_paddle:
                        self.label_speech_status.setText('语音识别: PaddleSpeech (离线) ✓')
                        self.label_speech_status.setStyleSheet('color: #4CAF50; padding: 5px; font-weight: bold;')
                    else:
                        self.label_speech_status.setText('语音识别: Google (在线) ⚠')
                        self.label_speech_status.setStyleSheet('color: #ff9800; padding: 5px; font-weight: bold;')
                
                # 重新初始化句子分析器（使用真实语音识别）
                self.sentence_analyzer = SentenceAnalyzer(
                    audio_recorder=self.audio_recorder,
                    speech_recognizer=self.speech_recognizer
                )
                print("句子分析器已启用真实语音识别")
                
            except Exception as e:
                print(f"音频录制/语音识别初始化失败: {e}")
                print("将使用模拟语音内容")
                import traceback
                traceback.print_exc()
                self.audio_recorder = None
                self.speech_recognizer = None
                
                # 创建不带识别功能的句子分析器
                self.sentence_analyzer = SentenceAnalyzer()
                print("句子分析器使用模拟内容（无真实识别）")
                
                # 更新状态显示为失败
                if hasattr(self, 'label_speech_status'):
                    self.label_speech_status.setText('语音识别: 未启用 ✗')
                    self.label_speech_status.setStyleSheet('color: #f44336; padding: 5px; font-weight: bold;')
            
            self.analyzers_initialized = True
            print("所有分析器初始化完成")
            
        except Exception as e:
            print(f"分析器初始化失败: {e}")
            import traceback
            traceback.print_exc()
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle('AI心鉴多模态情感分析研判系统')
        self.setGeometry(100, 100, config.WINDOW_WIDTH, config.WINDOW_HEIGHT)
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局（水平）
        main_layout = QHBoxLayout(central_widget)
        
        # 创建四个主要区域
        left_panel = self.create_left_panel()     # 眼部行为
        center_panel = self.create_center_panel() # 视频显示
        right_panel = self.create_right_panel()   # 面部表情和语音
        body_panel = self.create_body_panel()     # 肢体动作
        
        # 创建左侧选项卡 - 眼部行为和健康风险
        left_tabs = QTabWidget()
        left_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #4A5B8B;
                background-color: #2A3B6B;
                border-radius: 5px;
            }
            QTabBar::tab {
                background-color: #1A2B5B;
                color: #E8F4FD;
                border: 1px solid #4A5B8B;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                padding: 5px 10px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #2A3B6B;
                color: #FFFFFF;
            }
            QTabBar::tab:hover {
                background-color: #3A4B7B;
            }
        """)
        
        # 添加眼部行为分析选项卡
        left_tabs.addTab(left_panel, "眼部行为分析")
        
        # 创建健康风险显示面板
        health_panel = self.create_health_panel()
        left_tabs.addTab(health_panel, "健康风险监测")
        
        # 添加到主布局
        main_layout.addWidget(left_tabs, 2)
        main_layout.addWidget(center_panel, 3)
        
        # 创建右侧拆分器 - 面部/语音和肢体动作
        right_splitter = QSplitter(Qt.Vertical)
        right_splitter.addWidget(right_panel)
        right_splitter.addWidget(body_panel)
        right_splitter.setStretchFactor(0, 1)  # 上方面板占比
        right_splitter.setStretchFactor(1, 1)  # 下方面板占比
        
        # 添加拆分器到主布局
        main_layout.addWidget(right_splitter, 3)
        
        # 状态栏
        self.create_status_bar()
        
        # 应用样式
        self.apply_styles()

    def create_health_panel(self) -> QWidget:
        """
        创建健康风险显示面板
        
        Returns:
            QWidget: 健康风险显示面板
        """
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # 标题
        title = QLabel('健康风险监测')
        title.setFont(QFont('Arial', 10, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 健康风险仪表盘图表
        self.health_gauge_chart = HealthRiskGaugeChart(width=5, height=2.5)
        layout.addWidget(self.health_gauge_chart)
        
        # 健康风险趋势图表
        self.health_trend_chart = HealthRiskTrendChart(width=5, height=2.5)
        layout.addWidget(self.health_trend_chart)
        
        # 健康指标雷达图
        self.health_indicators_chart = HealthIndicatorsChart(width=5, height=2.5)
        layout.addWidget(self.health_indicators_chart)
        
        # 健康风险因素对比图
        self.health_factors_chart = HealthRiskFactorsChart(width=5, height=2.5)
        layout.addWidget(self.health_factors_chart)
        
        # 抑郁症风险显示（保留用于更新）
        self.label_depression_risk = QLabel('抑郁症风险: 正常 (0.0%)')
        self.label_depression_risk.setFont(QFont('Arial', 9))
        self.label_depression_risk.setStyleSheet('color: green; font-weight: bold;')
        self.label_depression_risk.hide()  # 隐藏但不删除，因为update_health_labels需要用到
        
        # 猝死风险显示（保留用于更新）
        self.label_sudden_death_risk = QLabel('猝死风险: 正常 (0.0%)')
        self.label_sudden_death_risk.setFont(QFont('Arial', 9))
        self.label_sudden_death_risk.setStyleSheet('color: green; font-weight: bold;')
        self.label_sudden_death_risk.hide()  # 隐藏但不删除，因为update_health_labels需要用到
        
        return panel

    def create_body_panel(self) -> QWidget:
        """
        创建肢体动作分析面板
        
        Returns:
            QWidget: 肢体动作分析面板
        """
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # 标题
        title = QLabel('肢体动作分析')
        title.setFont(QFont('Arial', 12, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 肢体异常评分图表
        self.body_pose_chart = BodyPoseAbnormalityChart()
        layout.addWidget(self.body_pose_chart)
        
        # 肢体语言多通道图表
        self.body_multi_chart = BodyLanguageMultiChart()
        layout.addWidget(self.body_multi_chart)
        
        # 肢体语言指标组
        metrics_group = QGroupBox('肢体语言指标')
        metrics_layout = QGridLayout()
        
        self.label_posture_change = QLabel('姿势变化: 0.00')
        self.label_arm_activity = QLabel('手臂活动: 0.00')
        self.label_hand_to_face = QLabel('手接触面部: 0.00')
        self.label_shoulder_tension = QLabel('肩部紧张度: 0.00')
        self.label_body_asymmetry = QLabel('身体不对称度: 0.00')
        self.label_barrier_gestures = QLabel('防御姿势指数: 0.00')
        
        metrics_layout.addWidget(self.label_posture_change, 0, 0)
        metrics_layout.addWidget(self.label_arm_activity, 0, 1)
        metrics_layout.addWidget(self.label_hand_to_face, 1, 0)
        metrics_layout.addWidget(self.label_shoulder_tension, 1, 1)
        metrics_layout.addWidget(self.label_body_asymmetry, 2, 0)
        metrics_layout.addWidget(self.label_barrier_gestures, 2, 1)
        
        for i in range(metrics_layout.count()):
            item = metrics_layout.itemAt(i).widget()
            if isinstance(item, QLabel):
                item.setFont(QFont('Arial', 9))
        
        metrics_group.setLayout(metrics_layout)
        layout.addWidget(metrics_group)
        
        # 学术参考（压缩为一行）
        reference_label = QLabel('学术依据: Navarro & Karlins (2008), Vrij (2008), DePaulo et al. (2003)')
        reference_label.setFont(QFont('Arial', 7))
        reference_label.setStyleSheet('color: gray; padding: 5px;')
        layout.addWidget(reference_label)
        
        return panel

    def create_left_panel(self) -> QWidget:
        """
        创建左侧面板 - 眼部行为分析
        
        Returns:
            QWidget: 左侧面板
        """
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # 标题
        title = QLabel('眼部行为分析')
        title.setFont(QFont('Arial', 12, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 眨眼频率图表
        self.blink_chart = BlinkRateChart()
        layout.addWidget(self.blink_chart)
        
        # 实时指标显示
        metrics_group = QGroupBox('实时指标')
        metrics_layout = QVBoxLayout()
        
        self.label_blink_rate = QLabel('眨眼频率: -- 次/分钟')
        self.label_blink_count = QLabel('眨眼总数: 0 次')
        self.label_gaze_direction = QLabel('凝视方向: center')
        self.label_pupil_diameter = QLabel('瞳孔直径: -- (估算)')
        self.label_pupil_change = QLabel('瞳孔变化率: -- %')
        
        for label in [self.label_blink_rate, self.label_blink_count, 
                     self.label_gaze_direction, self.label_pupil_diameter,
                     self.label_pupil_change]:
            label.setFont(QFont('Arial', 9))
            metrics_layout.addWidget(label)
        
        metrics_group.setLayout(metrics_layout)
        layout.addWidget(metrics_group)
        
        # 凝视方向分布图
        self.gaze_plot = GazeDirectionPlot()
        layout.addWidget(self.gaze_plot)
        
        # 学术参考
        reference_label = QLabel(
            '学术依据:\n'
            '• Porter & Ten Brinke (2008)\n'
            '  认知负荷与眨眼模式\n'
            '• Mann et al. (2002)\n'
            '  视线方向与认知活动'
        )
        reference_label.setFont(QFont('Arial', 7))
        reference_label.setWordWrap(True)
        reference_label.setStyleSheet('color: gray; padding: 5px;')
        layout.addWidget(reference_label)
        
        layout.addStretch()
        return panel
    
    def create_center_panel(self) -> QWidget:
        """
        创建中央面板 - 视频显示和控制（支持实时分析和视频分析）
        
        Returns:
            QWidget: 中央面板
        """
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # 标题
        title = QLabel('分析模式')
        title.setFont(QFont('Arial', 12, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # 创建模式切换选项卡
        self.mode_tabs = QTabWidget()
        self.mode_tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 2px solid #4A5B8B;
                background-color: #1A2B5B;
                border-radius: 5px;
            }
            QTabBar::tab {
                background-color: #2A3B6B;
                color: #E8F4FD;
                border: 2px solid #4A5B8B;
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                padding: 8px 15px;
                margin-right: 3px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background-color: #1A2B5B;
                color: #FFFFFF;
            }
            QTabBar::tab:hover {
                background-color: #3A4B7B;
            }
        """)
        
        # 实时分析选项卡
        realtime_tab = self._create_realtime_analysis_tab()
        self.mode_tabs.addTab(realtime_tab, "📹 实时分析")
        
        # 视频分析选项卡
        video_tab = self._create_video_analysis_tab()
        self.mode_tabs.addTab(video_tab, "🎬 视频分析")
        
        layout.addWidget(self.mode_tabs)
        
        return panel
    
    def _create_realtime_analysis_tab(self) -> QWidget:
        """创建实时分析选项卡（原有的中央面板内容）"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 画中画控制
        pip_control_layout = QHBoxLayout()
        
        self.pip_checkbox = QCheckBox('启用画中画')
        self.pip_checkbox.setChecked(True)
        self.pip_checkbox.toggled.connect(self.toggle_pip)
        
        # 添加切换按钮
        self.btn_swap_views = QPushButton('切换视图')
        self.btn_swap_views.setToolTip('交换大屏和小屏显示内容')
        self.btn_swap_views.clicked.connect(self.swap_pip_views)
        self.btn_swap_views.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                border: 2px solid #7B1FA2;
                border-radius: 5px;
                padding: 5px 10px;
                font-weight: bold;
                color: white;
                font-size: 10px;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
            QPushButton:pressed {
                background-color: #6A1B9A;
            }
        """)
        
        pip_control_layout.addWidget(self.pip_checkbox)
        pip_control_layout.addWidget(self.btn_swap_views)
        pip_control_layout.addStretch()
        
        layout.addLayout(pip_control_layout)
        
        # 视频显示标签
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setScaledContents(False)  # 禁用自动缩放
        self.video_label.setStyleSheet('background-color: black; border: 2px solid gray;')
        layout.addWidget(self.video_label)
        
        # 控制按钮
        control_layout = QHBoxLayout()
        
        # 开始分析按钮 - 绿色
        self.btn_start = QPushButton('开始分析')
        self.btn_start.setFont(QFont('Arial', 11, QFont.Bold))
        self.btn_start.setMinimumHeight(40)
        self.btn_start.clicked.connect(self.start_analysis)
        self.btn_start.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                border: 2px solid #45a049;
                border-radius: 5px;
                padding: 8px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:pressed {
                background-color: #3d8b40;
            }
        """)
        
        # 停止分析按钮 - 红色
        self.btn_stop = QPushButton('停止分析')
        self.btn_stop.setFont(QFont('Arial', 11, QFont.Bold))
        self.btn_stop.setMinimumHeight(40)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self.stop_analysis)
        self.btn_stop.setStyleSheet("""
            QPushButton {
                background-color: #f44336;
                border: 2px solid #da190b;
                border-radius: 5px;
                padding: 8px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #da190b;
            }
            QPushButton:pressed {
                background-color: #c1170a;
            }
        """)
        
        # 重置按钮 - 橙色
        self.btn_reset = QPushButton('重置')
        self.btn_reset.setFont(QFont('Arial', 11))
        self.btn_reset.setMinimumHeight(40)
        self.btn_reset.clicked.connect(self.reset_system)
        self.btn_reset.setStyleSheet("""
            QPushButton {
                background-color: #ff9800;
                border: 2px solid #e68900;
                border-radius: 5px;
                padding: 8px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #e68900;
            }
            QPushButton:pressed {
                background-color: #cc7700;
            }
        """)
        
        # 生成报告按钮 - 蓝色
        self.btn_report = QPushButton('生成报告')
        self.btn_report.setFont(QFont('Arial', 11))
        self.btn_report.setMinimumHeight(40)
        self.btn_report.clicked.connect(self.generate_report)
        self.btn_report.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                border: 2px solid #1976D2;
                border-radius: 5px;
                padding: 8px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #1565C0;
            }
        """)
        
        control_layout.addWidget(self.btn_start)
        control_layout.addWidget(self.btn_stop)
        control_layout.addWidget(self.btn_reset)
        control_layout.addWidget(self.btn_report)
        
        layout.addLayout(control_layout)
        
        # 可信度评分图表
        self.credibility_chart = CredibilityChart()
        layout.addWidget(self.credibility_chart)
        
        # 各模态评分图表
        self.modality_chart = ModalityScoresChart()
        layout.addWidget(self.modality_chart)
        
        return tab
    
    def _create_video_analysis_tab(self) -> QWidget:
        """创建视频分析选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 视频上传和控制区
        upload_layout = QHBoxLayout()
        
        self.btn_load_video = QPushButton('📂 加载视频')
        self.btn_load_video.setFont(QFont('Arial', 10, QFont.Bold))
        self.btn_load_video.clicked.connect(self.load_video_file)
        self.btn_load_video.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                border: 2px solid #1976D2;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        
        self.btn_analyze_video = QPushButton('▶ 开始分析')
        self.btn_analyze_video.setFont(QFont('Arial', 10, QFont.Bold))
        self.btn_analyze_video.setEnabled(False)
        self.btn_analyze_video.clicked.connect(self.start_video_analysis)
        self.btn_analyze_video.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                border: 2px solid #45a049;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QPushButton:disabled {
                background-color: #666666;
                border-color: #555555;
            }
        """)
        
        upload_layout.addWidget(self.btn_load_video)
        upload_layout.addWidget(self.btn_analyze_video)
        upload_layout.addStretch()
        layout.addLayout(upload_layout)
        
        # 视频信息显示
        self.label_video_info = QLabel('未加载视频')
        self.label_video_info.setFont(QFont('Arial', 9))
        self.label_video_info.setStyleSheet('color: #E8F4FD; padding: 5px;')
        layout.addWidget(self.label_video_info)
        
        # 分析进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #4A5B8B;
                border-radius: 5px;
                text-align: center;
                color: white;
                background-color: #2A3B6B;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # 视频播放器
        self.video_display_label = QLabel()
        self.video_display_label.setMinimumSize(640, 480)
        self.video_display_label.setAlignment(Qt.AlignCenter)
        self.video_display_label.setStyleSheet('background-color: black; border: 2px solid gray;')
        layout.addWidget(self.video_display_label)
        
        # 播放控制
        playback_layout = QHBoxLayout()
        
        self.btn_play_pause = QPushButton('▶ 播放')
        self.btn_play_pause.setEnabled(False)
        self.btn_play_pause.clicked.connect(self.toggle_video_playback)
        self.btn_play_pause.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                border: 2px solid #1976D2;
                border-radius: 5px;
                padding: 5px 15px;
                color: white;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:disabled {
                background-color: #666666;
            }
        """)
        
        self.slider_video_timeline = QSlider(Qt.Horizontal)
        self.slider_video_timeline.setEnabled(False)
        # 使用 sliderReleased 代替 sliderMoved，避免拖动时频繁更新
        self.slider_video_timeline.valueChanged.connect(self.on_slider_value_changed)
        self.slider_video_timeline.sliderPressed.connect(self.on_slider_pressed)
        self.slider_video_timeline.sliderReleased.connect(self.on_slider_released)
        self.slider_video_timeline.setStyleSheet("""
            QSlider::groove:horizontal {
                border: 1px solid #4A5B8B;
                height: 8px;
                background: #2A3B6B;
                margin: 2px 0;
                border-radius: 4px;
            }
            QSlider::handle:horizontal {
                background: #2196F3;
                border: 1px solid #1976D2;
                width: 18px;
                margin: -5px 0;
                border-radius: 9px;
            }
            QSlider::handle:horizontal:hover {
                background: #1976D2;
            }
        """)
        
        self.label_video_time = QLabel('00:00 / 00:00')
        self.label_video_time.setFont(QFont('Arial', 9))
        self.label_video_time.setStyleSheet('color: #E8F4FD;')
        self.label_video_time.setMinimumWidth(100)
        
        playback_layout.addWidget(self.btn_play_pause)
        playback_layout.addWidget(self.slider_video_timeline)
        playback_layout.addWidget(self.label_video_time)
        layout.addLayout(playback_layout)
        
        # 全局时间轴
        self.timeline_widget = TimelineWidget()
        self.timeline_widget.timeJumpRequested.connect(self.jump_to_video_time)
        layout.addWidget(self.timeline_widget)
        
        # 生成视频报告按钮
        self.btn_generate_video_report = QPushButton('📄 生成视频分析报告')
        self.btn_generate_video_report.setFont(QFont('Arial', 10, QFont.Bold))
        self.btn_generate_video_report.setEnabled(False)
        self.btn_generate_video_report.clicked.connect(self.generate_video_report)
        self.btn_generate_video_report.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                border: 2px solid #7B1FA2;
                border-radius: 5px;
                padding: 8px 15px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
            QPushButton:disabled {
                background-color: #666666;
                border-color: #555555;
            }
        """)
        layout.addWidget(self.btn_generate_video_report)
        
        return tab
    
    def create_right_panel(self) -> QWidget:
        """
        创建右侧面板 - 面部表情与语音分析
        
        Returns:
            QWidget: 右侧面板
        """
        panel = QWidget()
        layout = QVBoxLayout(panel)
        
        # 创建选项卡
        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                border: 1px solid #4A5B8B;
                background-color: #2A3B6B;
                border-radius: 5px;
            }
            QTabBar::tab {
                background-color: #1A2B5B;
                color: #E8F4FD;
                border: 1px solid #4A5B8B;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                padding: 5px 10px;
                margin-right: 2px;
            }
            QTabBar::tab:selected {
                background-color: #2A3B6B;
                border-bottom: 1px solid #2A3B6B;
            }
        """)
        
        # 面部表情选项卡
        face_tab = QWidget()
        face_layout = QVBoxLayout(face_tab)
        
        # 标题
        face_title = QLabel('面部表情分析')
        face_title.setFont(QFont('Arial', 11, QFont.Bold))
        face_title.setAlignment(Qt.AlignCenter)
        face_layout.addWidget(face_title)
        
        # 嘴部微表情图表
        self.mouth_chart = MouthExpressionChart()
        face_layout.addWidget(self.mouth_chart)
        
        # 添加AU动作单元图表
        self.au_chart = ActionUnitsChart()
        face_layout.addWidget(self.au_chart)
        
        # 面部动作单元
        au_group = QGroupBox('面部动作单元 (AU)')
        au_layout = QVBoxLayout()
        
        self.label_au4 = QLabel('AU4 (眉头紧锁): 0.00')
        self.label_au12 = QLabel('AU12 (微笑): 0.00')
        self.label_au14 = QLabel('AU14 (嘴角收紧): 0.00')
        self.label_au15 = QLabel('AU15 (嘴角下拉): 0.00')
        self.label_au23 = QLabel('AU23 (嘴唇紧抿): 0.00')
        
        for label in [self.label_au4, self.label_au12, self.label_au14,
                     self.label_au15, self.label_au23]:
            label.setFont(QFont('Arial', 9))
            au_layout.addWidget(label)
        
        au_group.setLayout(au_layout)
        face_layout.addWidget(au_group)
        
        # 头部运动
        head_group = QGroupBox('头部运动')
        head_layout = QVBoxLayout()
        
        self.label_head_pose = QLabel('姿态: Pitch=0° Yaw=0° Roll=0°')
        self.label_nod_freq = QLabel('点头频率: 0 次/分钟')
        self.label_shake_freq = QLabel('摇头频率: 0 次/分钟')
        
        for label in [self.label_head_pose, self.label_nod_freq, 
                     self.label_shake_freq]:
            label.setFont(QFont('Arial', 9))
            head_layout.addWidget(label)
        
        head_group.setLayout(head_layout)
        face_layout.addWidget(head_group)
        
        # 添加到选项卡
        tabs.addTab(face_tab, "面部表情")
        
        # 语音分析选项卡
        audio_tab = QWidget()
        audio_layout = QVBoxLayout(audio_tab)
        
        # 标题
        audio_title = QLabel('语音特征分析')
        audio_title.setFont(QFont('Arial', 11, QFont.Bold))
        audio_title.setAlignment(Qt.AlignCenter)
        audio_layout.addWidget(audio_title)
        
        # 语音基频图表
        self.pitch_chart = PitchChart()
        audio_layout.addWidget(self.pitch_chart)
        
        # 语音能量图表
        self.energy_chart = AudioEnergyChart()
        audio_layout.addWidget(self.energy_chart)
        
        # 停顿分析图表
        self.pause_chart = PauseAnalysisChart()
        audio_layout.addWidget(self.pause_chart)
        
        # 语音异常评分图表
        self.audio_abnormality_chart = AudioAbnormalityChart()
        audio_layout.addWidget(self.audio_abnormality_chart)
        
        # 语音特征
        audio_group = QGroupBox('语音特征指标')
        audio_metrics_layout = QVBoxLayout()
        
        self.label_pitch = QLabel('当前音调: -- Hz')
        self.label_pitch_change = QLabel('音调变化: -- Hz')
        self.label_pause_count = QLabel('停顿次数: 0 次/分钟')
        self.label_pause_duration = QLabel('平均停顿: -- 秒')
        
        for label in [self.label_pitch, self.label_pitch_change,
                     self.label_pause_count, self.label_pause_duration]:
            label.setFont(QFont('Arial', 9))
            audio_metrics_layout.addWidget(label)
        
        audio_group.setLayout(audio_metrics_layout)
        audio_layout.addWidget(audio_group)
        
        # 添加到选项卡
        tabs.addTab(audio_tab, "语音分析")
        
        # 心率分析选项卡
        heart_tab = QWidget()
        heart_layout = QVBoxLayout(heart_tab)
        
        # 标题
        heart_title = QLabel('心率与脉搏分析')
        heart_title.setFont(QFont('Arial', 11, QFont.Bold))
        heart_title.setAlignment(Qt.AlignCenter)
        heart_layout.addWidget(heart_title)
        
        # 心率热力图显示（小屏幕）
        rgb_video_group = QGroupBox('心率检测热力图')
        rgb_video_layout = QVBoxLayout()
        
        self.heart_rgb_video_label = QLabel()
        self.heart_rgb_video_label.setAlignment(Qt.AlignCenter)
        self.heart_rgb_video_label.setMinimumSize(240, 180)
        self.heart_rgb_video_label.setMaximumSize(240, 180)
        self.heart_rgb_video_label.setScaledContents(True)
        self.heart_rgb_video_label.setStyleSheet('background-color: black; border: 2px solid #00FF00;')
        rgb_video_layout.addWidget(self.heart_rgb_video_label)
        
        # 添加热力图说明
        heatmap_info = QLabel('绿色轮廓区域为前额心率检测ROI')
        heatmap_info.setFont(QFont('Arial', 7))
        heatmap_info.setStyleSheet('color: #00FF00; padding: 2px;')
        heatmap_info.setAlignment(Qt.AlignCenter)
        rgb_video_layout.addWidget(heatmap_info)
        
        rgb_video_group.setLayout(rgb_video_layout)
        heart_layout.addWidget(rgb_video_group)
        
        # RGB信号波形图表（实时显示原始信号）
        self.rgb_signal_chart = RGBSignalChart()
        heart_layout.addWidget(self.rgb_signal_chart)
        
        # 心率图表
        self.heart_rate_chart = HeartRateChart()
        heart_layout.addWidget(self.heart_rate_chart)
        
        # 心率变异性图表
        self.hrv_chart = HRVChart()
        heart_layout.addWidget(self.hrv_chart)
        
        # 心率指标（两行布局）
        heart_group = QGroupBox('生理指标')
        heart_metrics_layout = QGridLayout()
        
        self.label_current_hr = QLabel('当前心率: -- BPM')
        self.label_avg_hr = QLabel('平均心率: -- BPM')
        self.label_hrv = QLabel('心率变异性: -- ')
        self.label_hr_confidence = QLabel('检测置信度: --%')
        self.label_hr_status = QLabel('状态: 正常')
        
        # 设置字体
        for label in [self.label_current_hr, self.label_avg_hr, 
                     self.label_hrv, self.label_hr_confidence, self.label_hr_status]:
            label.setFont(QFont('Arial', 9))
        
        # 第一行：当前心率、平均心率、心率变异性
        heart_metrics_layout.addWidget(self.label_current_hr, 0, 0)
        heart_metrics_layout.addWidget(self.label_avg_hr, 0, 1)
        heart_metrics_layout.addWidget(self.label_hrv, 0, 2)
        
        # 第二行：检测置信度、状态
        heart_metrics_layout.addWidget(self.label_hr_confidence, 1, 0)
        heart_metrics_layout.addWidget(self.label_hr_status, 1, 1)
        
        heart_group.setLayout(heart_metrics_layout)
        heart_layout.addWidget(heart_group)
        
        # 添加到选项卡
        tabs.addTab(heart_tab, "心率分析")
        
        # 语句内容选项卡（新增）
        sentences_tab = QWidget()
        sentences_layout = QVBoxLayout(sentences_tab)
        
        # 标题
        sentences_title = QLabel('语音识别内容')
        sentences_title.setFont(QFont('Arial', 11, QFont.Bold))
        sentences_title.setAlignment(Qt.AlignCenter)
        sentences_layout.addWidget(sentences_title)
        
        # 语音识别状态
        self.label_speech_status = QLabel('语音识别: Vosk (离线)')
        self.label_speech_status.setFont(QFont('Arial', 9))
        self.label_speech_status.setStyleSheet('color: #4CAF50; padding: 5px; font-weight: bold;')
        sentences_layout.addWidget(self.label_speech_status)
        
        # 句子计数
        self.label_sentence_count = QLabel('已识别句子: 0 句')
        self.label_sentence_count.setFont(QFont('Arial', 9))
        self.label_sentence_count.setStyleSheet('color: #E8F4FD; padding: 5px;')
        sentences_layout.addWidget(self.label_sentence_count)
        
        # 语句显示区域
        self.sentences_display = QTextEdit()
        self.sentences_display.setReadOnly(True)
        self.sentences_display.setPlaceholderText('开始分析后，识别到的语音内容将显示在这里...')
        self.sentences_display.setStyleSheet("""
            QTextEdit {
                background-color: #1A2B5B;
                color: #E8F4FD;
                border: 2px solid #4A5B8B;
                border-radius: 5px;
                padding: 10px;
                font-size: 10pt;
                line-height: 1.5;
            }
        """)
        sentences_layout.addWidget(self.sentences_display)
        
        # 清空按钮
        btn_clear_sentences = QPushButton('清空语句记录')
        btn_clear_sentences.clicked.connect(self.clear_sentences)
        btn_clear_sentences.setStyleSheet("""
            QPushButton {
                background-color: #ff9800;
                border: 2px solid #e68900;
                border-radius: 5px;
                padding: 5px 10px;
                font-weight: bold;
                color: white;
            }
            QPushButton:hover {
                background-color: #e68900;
            }
        """)
        sentences_layout.addWidget(btn_clear_sentences)
        
        # 添加到选项卡
        tabs.addTab(sentences_tab, "语句")
        
        # 将选项卡添加到主布局
        layout.addWidget(tabs)
        
        # 学术参考（压缩为一行）
        reference_label = QLabel('学术依据: Ekman & Friesen (1978), Vrij (2008), DePaulo et al. (2003)')
        reference_label.setFont(QFont('Arial', 7))
        reference_label.setStyleSheet('color: gray; padding: 5px;')
        layout.addWidget(reference_label)
        
        layout.addStretch()
        return panel
    
    def create_status_bar(self):
        """创建底部状态栏"""
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        
        # 系统状态
        self.status_label = QLabel('系统状态: 就绪')
        self.status_label.setFont(QFont('Arial', 10))
        
        # 可信度评分
        self.credibility_label = QLabel('可信度评分: --')
        self.credibility_label.setFont(QFont('Arial', 10, QFont.Bold))
        
        # 研判结论
        self.judgment_label = QLabel('研判结论: --')
        self.judgment_label.setFont(QFont('Arial', 10, QFont.Bold))
        
        # 置信度
        self.confidence_label = QLabel('置信度: --')
        self.confidence_label.setFont(QFont('Arial', 9))
        
        # 添加到状态栏
        self.statusBar.addWidget(self.status_label, 1)
        self.statusBar.addPermanentWidget(self.credibility_label, 1)
        self.statusBar.addPermanentWidget(self.judgment_label, 1)
        self.statusBar.addPermanentWidget(self.confidence_label, 1)
        
        # 显示初始化提示
        self.statusBar.showMessage('准备就绪。点击"开始分析"按钮开始。', 5000)
    
    def apply_styles(self):
        """应用样式表 - 深蓝色主题"""
        self.setStyleSheet("""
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
            QPushButton:disabled {
                background-color: #6B7B9B;
                color: #9BA8C8;
            }
            QCheckBox {
                color: white;
                spacing: 5px;
            }
            QCheckBox::indicator {
                width: 15px;
                height: 15px;
            }
            QCheckBox::indicator:checked {
                background-color: #45a049;
                border: 2px solid white;
                border-radius: 3px;
            }
            QCheckBox::indicator:unchecked {
                background-color: #666666;
                border: 2px solid white;
                border-radius: 3px;
            }
        """)
    
    # 实现必要的功能方法
    def toggle_pip(self, checked):
        """切换画中画显示"""
        if hasattr(self, 'pip_overlay'):
            if checked:
                self.pip_overlay.show()
            else:
                self.pip_overlay.hide()
    
    def swap_pip_views(self):
        """交换大屏和小屏显示内容"""
        self.pip_swapped = not self.pip_swapped
        print(f"视图已切换，当前状态: {'小画面显示原始，大画面显示分析' if self.pip_swapped else '大画面显示原始，小画面显示分析'}")
    
    def start_analysis(self):
        """开始分析 - 改进版（增加自动初始化）"""
        if not self.analyzers_initialized:
            # 尝试再次初始化
            print("分析器未初始化，尝试再次初始化...")
            self.init_analyzers()
            
            # 等待2秒，给予初始化时间
            for i in range(20):
                QApplication.processEvents()  # 保持UI响应
                time.sleep(0.1)
            
            # 再次检查
            if not self.analyzers_initialized:
                reply = QMessageBox.question(self, '初始化未完成', 
                                          '分析器尚未初始化完成，是否继续尝试？\n\n建议检查摄像头连接后再试。',
                                          QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
                if reply == QMessageBox.Yes:
                    # 用户选择继续，强制启动
                    print("用户选择强制启动...")
                    pass
                else:
                    return
        
        self.is_analyzing = True
        self.start_time = time.time()
        
        # 更新按钮状态
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)
        
        # 启动音频分析
        self.audio_analyzer.initialize_audio()
        
        # 启动音频录制（用于语音识别）
        if hasattr(self, 'audio_recorder') and self.audio_recorder:
            self.audio_recorder.start_recording()
            print("[GUI] 音频录制已启动")
        
        # 启动分析计时器（性能优化 - 降低到2Hz）
        self.analysis_timer.start(1000)  # 1Hz，进一步降低CPU负担，解决卡顿
        
        # 启动图表更新计时器（独立更新）
        self.chart_update_timer.start(200)  # 5Hz，保持图表流畅
        
        self.statusBar.showMessage('分析进行中...')
    
    def stop_analysis(self):
        """停止分析"""
        self.is_analyzing = False
        
        # 更新按钮状态
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)
        
        # 停止分析计时器
        self.analysis_timer.stop()
        
        # 停止图表更新计时器
        self.chart_update_timer.stop()
        
        # 停止音频分析
        self.audio_analyzer.stop_recording()
        
        # 停止音频录制
        if hasattr(self, 'audio_recorder') and self.audio_recorder:
            self.audio_recorder.stop_recording()
            print("[GUI] 音频录制已停止")
        
        # 隐藏画中画
        if hasattr(self, 'pip_overlay'):
            self.pip_overlay.hide()
        
        # 确保最终判断更新
        if hasattr(self, 'judgment_model'):
            self.judgment_model.update_judgment(
                self.eye_analyzer.get_current_metrics(), 
                self.facial_analyzer.get_current_metrics(), 
                self.audio_analyzer.get_current_metrics(),
                self.body_pose_analyzer.get_current_metrics()
            )
        
        self.statusBar.showMessage('分析已停止。')
    
    def reset_system(self):
        """重置系统状态"""
        if self.is_analyzing:
            self.stop_analysis()
        
        # 重置开始时间
        self.start_time = None
        
        # 重置切换状态
        self.pip_swapped = False
        
        # 隐藏画中画
        if hasattr(self, 'pip_overlay'):
            self.pip_overlay.hide()
        
        # 重置分析器
        self.eye_analyzer.reset()
        self.facial_analyzer.reset()
        self.audio_analyzer.reset()
        self.body_pose_analyzer.reset()
        if hasattr(self, 'heart_rate_analyzer'):
            self.heart_rate_analyzer.reset()
        self.judgment_model.reset()
        if hasattr(self, 'alert_system'):
            self.alert_system.clear_history()
        if hasattr(self, 'sentence_analyzer'):
            self.sentence_analyzer.reset()
        
        # 重置UI
        self.gaze_plot.reset()
        
        # 清空状态
        self.statusBar.showMessage('系统已重置。')
        
        # 清除标签
        self.credibility_label.setText('可信度评分: --')
        self.judgment_label.setText('研判结论: --')
        self.confidence_label.setText('置信度: --')
    
    def generate_report(self):
        """生成学术分析报告"""
        if not self.analyzers_initialized:
            QMessageBox.warning(self, '警告', '分析器尚未初始化完成。')
            return
            
        try:
            # 检查是否有分析数据
            if self.start_time is None:
                QMessageBox.warning(self, '警告', '请先进行分析再生成报告。')
                return
            
            # 获取当前指标
            eye_metrics = self.eye_analyzer.get_current_metrics() or {}
            facial_metrics = self.facial_analyzer.get_current_metrics() or {}
            audio_metrics = self.audio_analyzer.get_current_metrics() or {}
            body_metrics = self.body_pose_analyzer.get_current_metrics() or {}
            
            # 获取心率指标
            heart_metrics = {}
            if hasattr(self, 'heart_rate_analyzer'):
                heart_metrics = self.heart_rate_analyzer.get_current_metrics() or {}
            
            # 获取最终判断结果
            judgment_result = self.judgment_model.get_current_judgment() or {}
            
            # 获取时间线分析
            timeline_analysis_dict = self.judgment_model.get_timeline_analysis() or {}
            
            # 提取可疑时间段列表（PDF生成器需要列表格式）
            if isinstance(timeline_analysis_dict, dict):
                timeline_analysis = timeline_analysis_dict.get('suspicious_periods', [])
            else:
                timeline_analysis = []
            
            # 获取健康风险分析数据
            health_summary = self.health_monitor.get_health_summary()
            
            # 获取逐句分析数据（新增）
            sentences = []
            if hasattr(self, 'sentence_analyzer'):
                sentences = self.sentence_analyzer.get_all_sentences()
                print(f"[报告] 获取到 {len(sentences)} 个句子")
            
            # 获取实时提醒历史（新增）
            alert_history = []
            if hasattr(self, 'alert_system'):
                alert_history = self.alert_system.get_alert_history()
                print(f"[报告] 获取到 {len(alert_history)} 个提醒")
            
            # 将语音内容添加到时间段分析（新增）
            if timeline_analysis and sentences:
                from add_speech_to_timeline import add_speech_content_to_timeline
                timeline_analysis = add_speech_content_to_timeline(timeline_analysis, sentences)
                print(f"[报告] 已将语音内容添加到 {len(timeline_analysis)} 个时间段")
            
            # 提取可疑时间段的音频片段（新增）
            if timeline_analysis and hasattr(self, 'audio_recorder') and self.audio_recorder:
                print("[报告] 开始提取可疑时间段的音频片段...")
                audio_segments_dir = 'audio_segments'
                if not os.path.exists(audio_segments_dir):
                    os.makedirs(audio_segments_dir)
                
                for idx, moment in enumerate(timeline_analysis[:10], 1):  # 只提取前10个
                    start_time = moment.get('start_time', moment.get('timestamp', 0))
                    duration = moment.get('duration', 5)
                    end_time = start_time + duration
                    
                    audio_file = os.path.join(audio_segments_dir, f'suspicious_moment_{idx}.wav')
                    success = self.audio_recorder.extract_audio_segment(start_time, end_time, audio_file)
                    
                    if success:
                        moment['audio_file'] = audio_file
                        print(f"[报告] 音频片段 #{idx} 已保存: {audio_file}")
                    else:
                        print(f"[报告] 音频片段 #{idx} 提取失败")
            
            # 准备报告数据
            report_data = {
                'eye_metrics': self._cached_metrics.get('eye', {}),
                'facial_metrics': self._cached_metrics.get('facial', {}),
                'audio_metrics': self._cached_metrics.get('audio', {}),
                'body_metrics': self._cached_metrics.get('body', {}),
                'heart_metrics': self._cached_metrics.get('heart', {}),
                'judgment_result': judgment_result,
                'timeline_analysis': timeline_analysis,
                'health_analysis': health_summary,
                'sentences': sentences,  # 新增：逐句分析数据
                'alert_history': alert_history  # 新增：提醒历史
            }
            
            # 获取保存路径
            default_filename = f"多模态测谎分析报告_{int(time.time())}.pdf"
            save_path, _ = QFileDialog.getSaveFileName(
                self,
                "保存学术报告",
                default_filename,
                "PDF文件 (*.pdf)"
            )
            
            if not save_path:
                print("[报告] 用户取消了文件保存")
                return
            
            # 生成实用型PDF报告
            print("[实用报告] 开始生成...")
            success = self.pdf_generator.generate_report(report_data, save_path)
            
            if success:
                QMessageBox.information(
                    self, 
                    '成功', 
                    f'分析报告已生成！\n\n文件位置：{save_path}\n\n'
                    f'报告包含：\n'
                    f'• 研判结果与可信度评分\n'
                    f'• 各模块详细检测数据\n'
                    f'• 判断依据（含{len(self.pdf_generator.references_used)}篇学术文献）\n'
                    f'• 最可疑时间段分析\n'
                    f'• 健康风险评估'
                )
                print(f"[实用报告] 生成成功，引用文献数：{len(self.pdf_generator.references_used)}")
            else:
                QMessageBox.warning(self, '警告', '报告生成失败。')
        
        except Exception as e:
            QMessageBox.critical(self, '错误', f'生成报告失败：\n{str(e)}')
            import traceback
            traceback.print_exc()
    
    def update_video_frame(self):
        """更新视频帧 - 改进版（性能优化）"""
        # 移除初始化检查，即使未初始化也要尝试显示视频
        if not hasattr(self, 'video_processor'):
            return
        
        # 帧计数器，用于性能优化
        self.frame_count = getattr(self, 'frame_count', 0) + 1
            
        try:
            # 从摄像头获取帧
            ret, frame = self.video_processor.read_frame()
            
            if ret:
                # **关键：保存当前帧供分析使用**
                self.video_processor.current_frame = frame.copy()
                
                # 确保帧是RGB格式
                if len(frame.shape) == 3 and frame.shape[2] == 3:
                    # 已经是RGB格式
                    clean_frame = frame.copy()
                else:
                    clean_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # 如果正在分析，生成带覆盖的帧
                if self.is_analyzing:
                    try:
                        # 处理帧以生成3D面罩和骨骼
                        annotated_frame = self.create_annotated_frame(frame.copy())
                        
                        # 根据切换状态决定显示内容
                        if self.pip_swapped:
                            # 交换：大屏显示分析画面，小屏显示原始画面
                            self.display_frame(annotated_frame)
                            self.create_pip_overlay(clean_frame)
                        else:
                            # 默认：大屏显示原始画面，小屏显示分析画面
                            self.display_frame(clean_frame)
                            self.create_pip_overlay(annotated_frame)
                    except Exception as e:
                        print(f"分析处理错误: {e}")
                        import traceback
                        traceback.print_exc()
                        # 出错时显示原始帧
                        self.display_frame(clean_frame)
                else:
                    # 未分析时只显示原始帧
                    self.display_frame(clean_frame)
                
                # 更新心率选项卡中的RGB实时画面（无论是否在分析）
                self.update_heart_rgb_video(clean_frame)
            else:
                # 无法读取帧，显示错误信息
                if not hasattr(self, '_no_frame_warning_shown'):
                    print("警告: 无法从摄像头读取视频帧")
                    self._no_frame_warning_shown = True
                
        except Exception as e:
            if not hasattr(self, '_frame_error_shown'):
                print(f"更新视频帧错误: {e}")
                import traceback
                traceback.print_exc()
                self._frame_error_shown = True
    
    def create_annotated_frame(self, frame):
        """
        创建带注释的帧（3D面罩 + AR骨骼）
        
        Args:
            frame: 输入的RGB帧
            
        Returns:
            np.ndarray: 带注释的帧
        """
        try:
            # 复制帧以避免修改原始数据
            annotated = frame.copy()
            
            # 转换为BGR格式供MediaPipe使用
            bgr_frame = cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR)
            
            # 1. 添加3D面部面罩
            face_frame, face_metrics = self.facial_analyzer.process_frame(bgr_frame.copy())
            
            # 2. 添加AR骨骼
            pose_frame, body_metrics = self.body_pose_analyzer.process_frame(bgr_frame.copy())
            
            # 3. 合并两个覆盖层
            # 使用加权混合以保留两者的视觉效果
            combined = cv2.addWeighted(face_frame, 0.5, pose_frame, 0.5, 0)
            
            # 转换回RGB格式
            rgb_combined = cv2.cvtColor(combined, cv2.COLOR_BGR2RGB)
            
            return rgb_combined
            
        except Exception as e:
            print(f"创建注释帧错误: {e}")
            import traceback
            traceback.print_exc()
            # 出错时返回原始帧
            return frame
    
    def create_pip_overlay(self, pip_frame):
        """
        创建画中画覆盖层 - 改进版（位置调整到右下角）
        
        Args:
            pip_frame: 要在画中画中显示的帧
        """
        try:
            # 确保画中画复选框是选中的
            if not self.pip_checkbox.isChecked():
                if hasattr(self, 'pip_overlay'):
                    self.pip_overlay.hide()
                return
            
            # 获取主视频标签的尺寸
            main_width = self.video_label.width()
            main_height = self.video_label.height()
            
            # 计算画中画尺寸（缩小尺寸）
            pip_width = 280
            pip_height = 210
            
            # 计算画中画位置（左上角，留出边距）
            margin = 15
            pip_x = margin
            pip_y = margin
            
            # 调整画中画帧大小
            pip_resized = cv2.resize(pip_frame, (pip_width, pip_height))
            
            # 确保帧是RGB格式
            if len(pip_resized.shape) == 3:
                if pip_resized.shape[2] == 3:
                    # 已经是RGB
                    rgb_pip = pip_resized
                else:
                    rgb_pip = cv2.cvtColor(pip_resized, cv2.COLOR_BGR2RGB)
            else:
                print("警告：画中画帧格式不正确")
                return
            
            # 创建或更新画中画覆盖层
            if not hasattr(self, 'pip_overlay'):
                self.pip_overlay = QLabel(self.video_label)
                self.pip_overlay.setStyleSheet("""
                    QLabel {
                        border: 3px solid #00FF00;
                        background-color: #000;
                        border-radius: 6px;
                    }
                """)
                self.pip_overlay.setScaledContents(True)
                self.pip_overlay.raise_()
                print("画中画覆盖层已创建（右下角位置）")
            
            # 更新画中画位置和尺寸
            self.pip_overlay.setGeometry(pip_x, pip_y, pip_width, pip_height)
            
            # 转换为QImage并显示
            h, w, c = rgb_pip.shape
            bytes_per_line = c * w
            
            qt_image = QImage(rgb_pip.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(qt_image)
            self.pip_overlay.setPixmap(pixmap)
            self.pip_overlay.show()
            self.pip_overlay.raise_()
            
        except Exception as e:
            print(f"创建画中画错误: {e}")
            import traceback
            traceback.print_exc()
    
    def analyze_current_frame(self):
        """分析当前帧并更新UI（性能优化版）"""
        if not self.is_analyzing:
            return
        
        # 检查video_processor是否存在
        if not hasattr(self, 'video_processor'):
            return
        
        try:
            # 获取当前帧（复用视频帧，不重复读取）
            if not hasattr(self.video_processor, 'current_frame') or self.video_processor.current_frame is None:
                return
            
            frame = self.video_processor.current_frame
            
            # 转换为BGR格式供分析使用
            bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            
            # 分析音频片段
            audio_metrics = self.audio_analyzer.analyze_audio_chunk()
            audio_metrics_full = self.audio_analyzer.get_current_metrics()
            
            # 进行多模态分析并获取判断结果（降低频率）
            eye_metrics, facial_metrics, body_metrics, heart_metrics = self.process_video_frame(bgr_frame.copy())
            
            # 更新判断模型（包含心率数据）
            judgment = self.judgment_model.update_judgment(
                eye_metrics, facial_metrics, audio_metrics_full, body_metrics, heart_metrics
            )
            
            # 健康风险分析（每2次分析才更新一次）
            if not hasattr(self, '_health_analysis_counter'):
                self._health_analysis_counter = 0
            
            self._health_analysis_counter += 1
            if self._health_analysis_counter % 2 == 0:
                depression_analysis = self.health_monitor.analyze_depression_risk(
                    eye_metrics, facial_metrics, audio_metrics_full, body_metrics
                )
                sudden_death_analysis = self.health_monitor.analyze_sudden_death_risk(
                    eye_metrics, facial_metrics, audio_metrics_full, body_metrics
                )
                
                # 计算健康指标分数（用于雷达图）
                # 眨眼频率分数：正常范围10-20次/分钟，分数 = 100 - abs(blink_rate - 15) * 5
                blink_rate = eye_metrics.get('blink_rate', 15.0)
                blink_score = max(0, min(100, 100 - abs(blink_rate - 15) * 5))
                
                # 凝视稳定分数：gaze_avoidance越低越好，分数 = (1 - gaze_avoidance) * 100
                gaze_avoidance = eye_metrics.get('gaze_avoidance', 0.0)
                gaze_score = max(0, min(100, (1 - gaze_avoidance) * 100))
                
                # 面部表情分数：基于AU4、AU15、AU23，分数 = (1 - avg_au) * 100
                action_units = facial_metrics.get('action_units', {})
                au4 = action_units.get('AU4', 0.0)
                au15 = action_units.get('AU15', 0.0)
                au23 = action_units.get('AU23', 0.0)
                avg_au = (au4 + au15 + au23) / 3
                facial_score = max(0, min(100, (1 - avg_au) * 100))
                
                # 语音特征分数：基于语速和音调变化
                speech_rate = audio_metrics_full.get('speech_rate', 150.0)
                pitch_variability = audio_metrics_full.get('pitch_variability', 0.2)
                speech_rate_score = max(0, min(100, abs(speech_rate - 150) / 2))  # 150为正常值
                pitch_score = max(0, min(100, pitch_variability * 500))  # 0.2为正常值
                audio_score = max(0, min(100, 100 - (speech_rate_score + pitch_score) / 2))
                
                # 肢体活动分数：基于姿势变化和手臂活动
                posture_change = body_metrics.get('posture_change', 0.1)
                arm_activity = body_metrics.get('arm_activity', 0.1)
                body_score = max(0, min(100, (posture_change + arm_activity) * 500))
                
                # 心率稳定分数：基于心率变异性和心率值
                heart_rate = heart_metrics.get('heart_rate', 70.0)
                hrv = heart_metrics.get('hrv', 0.0)
                heart_rate_score = max(0, min(100, 100 - abs(heart_rate - 70) * 2))  # 70为正常值
                hrv_score = max(0, min(100, hrv * 100))  # HRV越高越好
                heart_score = max(0, min(100, (heart_rate_score + hrv_score) / 2))
                
                # 保存健康指标数据
                self._current_health_indicators = {
                    'blink_score': blink_score,
                    'gaze_score': gaze_score,
                    'facial_score': facial_score,
                    'audio_score': audio_score,
                    'body_score': body_score,
                    'heart_score': heart_score
                }
                
                # 更新健康风险显示
                self.update_health_labels(depression_analysis, sudden_death_analysis)
            
            # 实时异常检测和提醒
            self.alert_system.check_and_alert({
                'eye': eye_metrics,
                'audio': audio_metrics_full,
                'facial': facial_metrics,
                'body': body_metrics
            })
            
            # 逐句语音分析
            current_time = time.time()
            if self.sentence_analyzer:
                self.sentence_analyzer.update(audio_metrics_full, facial_metrics, current_time)
            
            # 缓存数据供图表更新使用
            self._cached_metrics = {
                'eye': eye_metrics,
                'facial': facial_metrics,
                'audio': audio_metrics_full,
                'body': body_metrics,
                'heart': heart_metrics,
                'judgment': judgment
            }
            
            # 更新状态栏和指标文本（轻量级）
            self.update_status_and_labels(eye_metrics, facial_metrics, audio_metrics_full, body_metrics, heart_metrics, judgment)
                
        except Exception as e:
            print(f"分析当前帧错误: {e}")
            import traceback
            traceback.print_exc()
    
    def update_charts_only(self):
        """独立的图表更新函数（性能优化）"""
        if not hasattr(self, '_cached_metrics') or not self._cached_metrics:
            return
        
        try:
            metrics = self._cached_metrics
            eye_metrics = metrics['eye']
            facial_metrics = metrics['facial']
            audio_metrics = metrics['audio']
            body_metrics = metrics['body']
            heart_metrics = metrics.get('heart', {})
            judgment = metrics['judgment']
            
            current_time = time.time()
            
            # 只更新图表，不更新文本标签
            # 眨眼频率图表
            blink_rate = eye_metrics.get('blink_rate', 0)
            self.blink_chart.update_data(blink_rate, current_time)
            self.blink_chart.refresh_plot()
            
            # 凝视方向分布图
            gaze_direction = eye_metrics.get('gaze_direction', 'center')
            if gaze_direction in ['center', 'left', 'right', 'up', 'down', 
                                'left_up', 'right_up', 'left_down', 'right_down']:
                self.gaze_plot.update_data(gaze_direction)
                self.gaze_plot.refresh_plot()
            
            # 嘴部微表情图表
            mouth_data = facial_metrics.get('mouth', {})
            mouth_intensity = mouth_data.get('intensity', 0)
            self.mouth_chart.update_data(mouth_intensity, current_time)
            self.mouth_chart.refresh_plot()
            
            # 语音图表
            pitch_data = audio_metrics.get('pitch', {})
            current_pitch = pitch_data.get('current_pitch', 0)
            if current_pitch > 0:
                self.pitch_chart.update_data(current_pitch, current_time)
                self.pitch_chart.refresh_plot()
            
            current_energy = audio_metrics.get('energy', 0)
            self.energy_chart.update_data(current_energy, current_time)
            self.energy_chart.refresh_plot()
            
            pause_data = audio_metrics.get('pause', {})
            pause_count = pause_data.get('pause_count', 0)
            self.pause_chart.update_data(pause_count, current_time)
            self.pause_chart.refresh_plot()
            
            abnormality_score = audio_metrics.get('abnormality_score', 0)
            self.audio_abnormality_chart.update_data(abnormality_score, current_time)
            self.audio_abnormality_chart.refresh_plot()
            
            # 肢体异常评分图表
            self.body_pose_chart.update_data(body_metrics.get('abnormality_score', 0), current_time)
            self.body_pose_chart.refresh_plot()
            
            # 肢体语言多通道图表
            channel_data = {
                'posture': body_metrics.get('posture_change', 0),
                'arms': body_metrics.get('arm_activity', 0),
                'face_touch': body_metrics.get('hand_to_face', 0),
                'tension': body_metrics.get('shoulder_tension', 0)
            }
            self.body_multi_chart.update_all_channels(channel_data, current_time)
            self.body_multi_chart.refresh_plot()
            
            # 心率图表
            if heart_metrics:
                heart_rate = heart_metrics.get('heart_rate', 0)
                hrv = heart_metrics.get('hrv', 0)
                avg_hr = heart_metrics.get('avg_heart_rate', 0)
                confidence = heart_metrics.get('confidence', 0)
                
                # 使用平均心率或当前心率
                display_hr = avg_hr if avg_hr > 0 else heart_rate
                
                # 只要有任何心率数据就更新图表（即使很小）
                if display_hr > 0 or confidence > 0:
                    # 使用当前心率而不是平均心率，更实时
                    hr_to_display = heart_rate if heart_rate > 0 else display_hr
                    if hr_to_display > 0:
                        self.heart_rate_chart.update_data(hr_to_display, current_time)
                        self.heart_rate_chart.refresh_plot()
                        
                        # 调试输出
                        if not hasattr(self, '_chart_update_count'):
                            self._chart_update_count = 0
                        self._chart_update_count += 1
                        if self._chart_update_count == 1 or self._chart_update_count % 20 == 0:
                            print(f"[图表更新] 心率图表已更新: HR={hr_to_display:.1f}, 第{self._chart_update_count}次")
                
                # HRV始终更新
                self.hrv_chart.update_data(hrv, current_time)
                self.hrv_chart.refresh_plot()
            
            # 可信度图表
            credibility = judgment['credibility_score']
            self.credibility_chart.update_data(credibility, current_time)
            self.credibility_chart.refresh_plot()
            
            # 各模态评分图表
            modality_scores = judgment['modality_scores']
            for modality, score in modality_scores.items():
                if modality in ['eye', 'facial', 'audio', 'body']:
                    label = {'eye': '眼部', 'facial': '面部', 'audio': '语音', 'body': '肢体'}[modality]
                    self.modality_chart.update_data(label, score, current_time)
            
            self.modality_chart.refresh_plot()
            
        except Exception as e:
            print(f"更新图表错误: {e}")
    
    def update_status_and_labels(self, eye_metrics, facial_metrics, audio_metrics, body_metrics, heart_metrics, judgment):
        """更新状态栏和指标文本（轻量级）"""
        try:
            # 更新状态栏
            credibility = judgment.get('credibility_score', 0)
            judgment_label = judgment.get('judgment_label', '未知')
            confidence = judgment.get('confidence', 0)
            
            self.credibility_label.setText(f'可信度评分: {credibility:.2f}')
            self.judgment_label.setText(f'研判结论: {judgment_label}')
            self.confidence_label.setText(f'置信度: {confidence:.2f}')
            
            # 更新文本标签（轻量级）
            # 眼部指标
            self.label_blink_rate.setText(f"眨眼频率: {eye_metrics.get('blink_rate', 0):.1f} 次/分钟")
            self.label_blink_count.setText(f"眨眼总数: {eye_metrics.get('blink_count', 0)} 次")
            self.label_gaze_direction.setText(f"凝视方向: {eye_metrics.get('gaze_direction', 'center')}")
            self.label_pupil_diameter.setText(f"瞳孔直径: {eye_metrics.get('pupil_diameter', 0):.2f} (估算)")
            self.label_pupil_change.setText(f"瞳孔变化率: {eye_metrics.get('pupil_change', 0):+.1f} %")
            
            # 面部动作单元
            aus = facial_metrics.get('action_units', {})
            self.label_au4.setText(f"AU4 (眉头紧锁): {aus.get('AU4', 0):.2f}")
            self.label_au12.setText(f"AU12 (微笑): {aus.get('AU12', 0):.2f}")
            self.label_au14.setText(f"AU14 (嘴角收紧): {aus.get('AU14', 0):.2f}")
            self.label_au15.setText(f"AU15 (嘴角下拉): {aus.get('AU15', 0):.2f}")
            self.label_au23.setText(f"AU23 (嘴唇紧抿): {aus.get('AU23', 0):.2f}")
            
            # 头部运动
            head_pose = facial_metrics.get('head_pose', {})
            self.label_head_pose.setText(
                f"姿态: Pitch={head_pose.get('pitch', 0):.1f}° "
                f"Yaw={head_pose.get('yaw', 0):.1f}° "
                f"Roll={head_pose.get('roll', 0):.1f}°"
            )
            self.label_nod_freq.setText(f"点头频率: {facial_metrics.get('nod_frequency', 0):.1f} 次/分钟")
            self.label_shake_freq.setText(f"摇头频率: {facial_metrics.get('shake_frequency', 0):.1f} 次/分钟")
            
            # 语音特征
            pitch_data = audio_metrics.get('pitch', {})
            pause_data = audio_metrics.get('pause', {})
            self.label_pitch.setText(f"当前音调: {pitch_data.get('current_pitch', 0):.1f} Hz")
            self.label_pitch_change.setText(f"音调变化: {pitch_data.get('pitch_change', 0):+.1f} Hz")
            self.label_pause_count.setText(f"停顿次数: {pause_data.get('pause_count', 0)} 次/分钟")
            self.label_pause_duration.setText(f"平均停顿: {pause_data.get('avg_pause_duration', 0):.2f} 秒")
            
            # 肢体语言指标
            self.label_posture_change.setText(f"姿势变化: {body_metrics.get('posture_change', 0):.2f}")
            self.label_arm_activity.setText(f"手臂活动: {body_metrics.get('arm_activity', 0):.2f}")
            self.label_hand_to_face.setText(f"手接触面部: {body_metrics.get('hand_to_face', 0):.2f}")
            self.label_shoulder_tension.setText(f"肩部紧张度: {body_metrics.get('shoulder_tension', 0):.2f}")
            self.label_body_asymmetry.setText(f"身体不对称度: {body_metrics.get('body_asymmetry', 0):.2f}")
            self.label_barrier_gestures.setText(f"防御姿势指数: {body_metrics.get('barrier_gestures', 0):.2f}")
            
            # 心率指标
            if heart_metrics:
                current_hr = heart_metrics.get('heart_rate', 0)
                avg_hr = heart_metrics.get('avg_heart_rate', 0)
                hrv = heart_metrics.get('hrv', 0)
                confidence_hr = heart_metrics.get('confidence', 0) * 100
                
                self.label_current_hr.setText(f"当前心率: {current_hr:.0f} BPM" if current_hr > 0 else "当前心率: -- BPM")
                self.label_avg_hr.setText(f"平均心率: {avg_hr:.0f} BPM" if avg_hr > 0 else "平均心率: -- BPM")
                self.label_hrv.setText(f"心率变异性: {hrv:.1f}")
                self.label_hr_confidence.setText(f"检测置信度: {confidence_hr:.0f}%")
                
                # 判断心率状态
                if current_hr > 0:
                    if current_hr > 100:
                        self.label_hr_status.setText('状态: 心率偏高')
                        self.label_hr_status.setStyleSheet('color: orange; font-weight: bold;')
                    elif current_hr < 60:
                        self.label_hr_status.setText('状态: 心率偏低')
                        self.label_hr_status.setStyleSheet('color: yellow; font-weight: bold;')
                    else:
                        self.label_hr_status.setText('状态: 正常')
                        self.label_hr_status.setStyleSheet('color: green; font-weight: bold;')
                else:
                    self.label_hr_status.setText('状态: 检测中...')
                    self.label_hr_status.setStyleSheet('color: gray;')
            
            # 异常检测
            if (eye_metrics.get('abnormality_score', 0) > 0.7 or
                facial_metrics.get('abnormality_score', 0) > 0.7 or
                audio_metrics.get('abnormality_score', 0) > 0.7 or
                body_metrics.get('abnormality_score', 0) > 0.7 or
                heart_metrics.get('abnormality_score', 0) > 0.6):  # 心率异常阈值稍低
                
                self.status_label.setText('系统状态: 检测到异常')
            else:
                self.status_label.setText('系统状态: 分析中')
            
            # 更新语句显示
            self.update_sentences_display()
                
        except Exception as e:
            print(f"更新状态和标签错误: {e}")
    
    def process_video_frame(self, frame):
        """
        处理视频帧
        应用眼部、面部和肢体姿态分析
        
        Args:
            frame: BGR格式的图像帧
        """
        try:
            # 检查分析器是否初始化
            if not hasattr(self, 'eye_analyzer') or not hasattr(self, 'facial_analyzer') or not hasattr(self, 'body_pose_analyzer'):
                print("分析器未初始化")
                return self.get_default_metrics()
            
            # 眼部分析
            eye_frame, eye_metrics = self.eye_analyzer.process_frame(frame)
            print(f"眼部分析结果: {len(eye_metrics)} 个指标")
            
            # 面部分析
            face_frame, facial_metrics = self.facial_analyzer.process_frame(frame)
            print(f"面部分析结果: {len(facial_metrics)} 个指标")
            
            # 肢体姿态分析
            pose_frame, body_metrics = self.body_pose_analyzer.process_frame(frame.copy())
            print(f"肢体分析结果: {len(body_metrics)} 个指标")
            
            # 心率分析（使用RGB帧）
            # 首次执行时打印确认信息
            if not hasattr(self, '_heart_rate_first_run'):
                self._heart_rate_first_run = True
                if hasattr(self, 'heart_rate_analyzer'):
                    print("[心率] 分析器已加载，开始处理...")
                else:
                    print("[心率] 警告：分析器未初始化！")
            
            if hasattr(self, 'heart_rate_analyzer'):
                try:
                    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    _, heart_metrics = self.heart_rate_analyzer.process_frame(rgb_frame)
                    
                    # 强制每次都输出调试信息（前100帧）或每30帧输出一次
                    force_debug = self.frame_count < 100
                    should_print = force_debug or (hasattr(self, 'frame_count') and self.frame_count % 30 == 0)
                    
                    if should_print:
                        hr = heart_metrics.get('heart_rate', 0)
                        avg_hr = heart_metrics.get('avg_heart_rate', 0)
                        conf = heart_metrics.get('confidence', 0)
                        buffer_filled = heart_metrics.get('buffer_filled', 0)
                        valid_count = heart_metrics.get('valid_measurements', 0)
                        print(f"[心率] 帧{self.frame_count} 当前={hr:.1f} 平均={avg_hr:.1f} BPM, 置信={conf:.2%}, 缓冲={buffer_filled:.1%}, 有效={valid_count}")
                except Exception as e:
                    print(f"[心率] 处理错误: {e}")
                    import traceback
                    traceback.print_exc()
                    heart_metrics = {'heart_rate': 0, 'abnormality_score': 0}
            else:
                heart_metrics = {'heart_rate': 0, 'abnormality_score': 0}
                if self.frame_count % 30 == 0:  # 每30帧提醒一次
                    print("[心率] 分析器未初始化")
            
            return eye_metrics, facial_metrics, body_metrics, heart_metrics
            
        except Exception as e:
            print(f"视频处理错误: {e}")
            import traceback
            traceback.print_exc()
            return self.get_default_metrics()
    
    def get_default_metrics(self):
        """获取默认指标数据"""
        eye_metrics = {
            'blink_rate': 0.0,
            'blink_count': 0,
            'gaze_direction': 'center',
            'pupil_diameter': 0.0,
            'pupil_change': 0.0,
            'abnormality_score': 0.0
        }
        
        facial_metrics = {
            'action_units': {
                'AU4': 0.0,
                'AU12': 0.0,
                'AU14': 0.0,
                'AU15': 0.0,
                'AU23': 0.0
            },
            'head_pose': {
                'pitch': 0.0,
                'yaw': 0.0,
                'roll': 0.0
            },
            'nod_frequency': 0.0,
            'shake_frequency': 0.0,
            'mouth': {'intensity': 0.0},
            'abnormality_score': 0.0
        }
        
        body_metrics = {
            'posture_change': 0.0,
            'arm_activity': 0.0,
            'hand_to_face': 0.0,
            'shoulder_tension': 0.0,
            'body_asymmetry': 0.0,
            'barrier_gestures': 0.0,
            'abnormality_score': 0.0
        }
        
        heart_metrics = {
            'heart_rate': 0.0,
            'avg_heart_rate': 0.0,
            'hrv': 0.0,
            'confidence': 0.0,
            'abnormality_score': 0.0
        }
        
        return eye_metrics, facial_metrics, body_metrics, heart_metrics
    
    def display_frame(self, frame):
        """
        显示视频帧 - 铺满显示区域
        
        Args:
            frame: RGB格式的图像帧
        """
        try:
            # 确保帧是有效的
            if frame is None or frame.size == 0:
                return
            
            # 转换为QImage
            height, width = frame.shape[:2]
            
            # 确保是RGB格式
            if len(frame.shape) == 3 and frame.shape[2] == 3:
                bytes_per_line = 3 * width
                q_image = QImage(frame.data, width, height, bytes_per_line, 
                                QImage.Format_RGB888)
            else:
                print("警告：帧格式不正确")
                return
            
            # 缩放到合适大小 - 使用KeepAspectRatioByExpanding铺满并裁剪
            pixmap = QPixmap.fromImage(q_image)
            label_size = self.video_label.size()
            
            # 计算缩放比例以填充整个区域
            scale_w = label_size.width() / width
            scale_h = label_size.height() / height
            scale = max(scale_w, scale_h)  # 使用较大的缩放比例以填充
            
            # 缩放图像
            new_width = int(width * scale)
            new_height = int(height * scale)
            scaled_pixmap = pixmap.scaled(new_width, new_height, 
                                          Qt.IgnoreAspectRatio, 
                                          Qt.SmoothTransformation)
            
            # 如果缩放后的图像比标签大，进行裁剪居中
            if new_width > label_size.width() or new_height > label_size.height():
                x_offset = (new_width - label_size.width()) // 2
                y_offset = (new_height - label_size.height()) // 2
                scaled_pixmap = scaled_pixmap.copy(x_offset, y_offset, 
                                                   label_size.width(), 
                                                   label_size.height())
            
            self.video_label.setPixmap(scaled_pixmap)
        except Exception as e:
            print(f"显示帧错误: {e}")
    
    def update_heart_rgb_video(self, frame):
        """
        更新心率选项卡中的热力图画面
        
        Args:
            frame: RGB格式的图像帧
        """
        try:
            # 确保帧是有效的
            if frame is None or frame.size == 0:
                return
            
            # 检查是否有心率视频标签
            if not hasattr(self, 'heart_rgb_video_label'):
                return
            
            # 生成热力图
            heatmap_frame = self.generate_heart_heatmap(frame)
            
            if heatmap_frame is None:
                # 如果无法生成热力图，显示原始帧
                heatmap_frame = frame
            
            # 转换为QImage
            height, width = heatmap_frame.shape[:2]
            
            # 确保是RGB格式
            if len(heatmap_frame.shape) == 3 and heatmap_frame.shape[2] == 3:
                bytes_per_line = 3 * width
                q_image = QImage(heatmap_frame.data, width, height, bytes_per_line, 
                                QImage.Format_RGB888)
            else:
                return
            
            # 缩放到小屏幕大小 (240x180)
            pixmap = QPixmap.fromImage(q_image)
            scaled_pixmap = pixmap.scaled(240, 180, 
                                         Qt.KeepAspectRatio, 
                                         Qt.SmoothTransformation)
            
            self.heart_rgb_video_label.setPixmap(scaled_pixmap)
        except Exception as e:
            if not hasattr(self, '_heart_video_error_shown'):
                print(f"更新心率热力图错误: {e}")
                self._heart_video_error_shown = True
    
    def generate_heart_heatmap(self, frame):
        """
        生成心率热力图
        优先使用RealSense深度图，否则使用心率ROI热力图
        
        Args:
            frame: RGB格式的图像帧
            
        Returns:
            热力图（RGB格式）
        """
        try:
            # 方法1: 尝试获取RealSense深度图
            if hasattr(self, 'video_processor') and self.video_processor:
                if hasattr(self.video_processor, 'use_realsense') and self.video_processor.use_realsense:
                    if hasattr(self.video_processor, 'current_depth_frame') and self.video_processor.current_depth_frame is not None:
                        depth_frame = self.video_processor.current_depth_frame
                        # 将深度图转换为热力图
                        depth_colormap = self.depth_to_heatmap(depth_frame)
                        if depth_colormap is not None:
                            return depth_colormap
            
            # 方法2: 基于心率ROI生成热力图
            if hasattr(self, 'heart_rate_analyzer') and self.heart_rate_analyzer:
                heatmap = self.create_heart_roi_heatmap(frame)
                if heatmap is not None:
                    return heatmap
            
            # 方法3: 返回None，调用者将显示原始帧
            return None
            
        except Exception as e:
            if not hasattr(self, '_heatmap_error_shown'):
                print(f"生成热力图错误: {e}")
                self._heatmap_error_shown = True
            return None
    
    def depth_to_heatmap(self, depth_frame):
        """
        将深度图转换为彩色热力图
        
        Args:
            depth_frame: 深度图数据
            
        Returns:
            RGB格式的热力图
        """
        try:
            # 归一化深度值到0-255
            depth_normalized = cv2.normalize(depth_frame, None, 0, 255, cv2.NORM_MINMAX)
            depth_normalized = depth_normalized.astype(np.uint8)
            
            # 应用颜色映射（COLORMAP_JET产生类似热力图的效果）
            depth_colormap = cv2.applyColorMap(depth_normalized, cv2.COLORMAP_JET)
            
            # 转换为RGB格式
            depth_colormap_rgb = cv2.cvtColor(depth_colormap, cv2.COLOR_BGR2RGB)
            
            return depth_colormap_rgb
            
        except Exception as e:
            print(f"深度图转换错误: {e}")
            return None
    
    def create_heart_roi_heatmap(self, frame):
        """
        基于心率ROI创建热力图
        突出显示用于心率检测的前额区域
        
        Args:
            frame: RGB格式的图像帧
            
        Returns:
            带热力图效果的RGB帧
        """
        try:
            # 转换为BGR格式供MediaPipe使用
            bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            
            # 使用心率分析器的face_mesh检测面部
            results = self.heart_rate_analyzer.face_mesh.process(frame.copy())
            
            if results and results.multi_face_landmarks:
                face_landmarks = results.multi_face_landmarks[0]
                height, width = frame.shape[:2]
                
                # 创建热力图基础（灰度转彩色）
                gray = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2GRAY)
                heatmap = cv2.applyColorMap(gray, cv2.COLORMAP_JET)
                
                # 提取前额区域（与心率分析器使用的相同区域）
                forehead_indices = [10, 338, 297, 332, 284, 251, 389, 356, 454, 
                                   323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 
                                   148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127]
                
                # 转换为像素坐标
                points = []
                for idx in forehead_indices:
                    if idx < len(face_landmarks.landmark):
                        landmark = face_landmarks.landmark[idx]
                        x = int(landmark.x * width)
                        y = int(landmark.y * height)
                        points.append([x, y])
                
                if len(points) >= 3:
                    # 创建掩码
                    points = np.array(points, dtype=np.int32)
                    mask = np.zeros((height, width), dtype=np.uint8)
                    cv2.fillConvexPoly(mask, points, 255)
                    
                    # 在热力图上突出显示ROI区域
                    # 绘制ROI轮廓
                    cv2.polylines(heatmap, [points], True, (0, 255, 0), 3)
                    
                    # 在ROI区域增加亮度
                    roi_mask_3ch = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
                    roi_mask_3ch = roi_mask_3ch.astype(float) / 255.0
                    heatmap = heatmap.astype(float)
                    heatmap = heatmap * (1 + roi_mask_3ch * 0.5)  # ROI区域增加50%亮度
                    heatmap = np.clip(heatmap, 0, 255).astype(np.uint8)
                
                # 转换为RGB格式
                heatmap_rgb = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
                
                return heatmap_rgb
            else:
                # 没有检测到面部，返回简单的热力图
                gray = cv2.cvtColor(bgr_frame, cv2.COLOR_BGR2GRAY)
                heatmap = cv2.applyColorMap(gray, cv2.COLORMAP_JET)
                heatmap_rgb = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
                return heatmap_rgb
                
        except Exception as e:
            if not hasattr(self, '_roi_heatmap_error_shown'):
                print(f"创建ROI热力图错误: {e}")
                self._roi_heatmap_error_shown = True
            return None
    
    def update_gui_elements(self, eye_metrics: dict, facial_metrics: dict,
                           audio_metrics: dict, body_metrics: dict, judgment: dict):
        """
        更新GUI元素
        
        Args:
            eye_metrics: 眼部指标
            facial_metrics: 面部指标
            audio_metrics: 语音指标
            body_metrics: 肢体指标
            judgment: 研判结果
        """
        current_time = time.time()
        
        # 更新左侧面板（眼部）
        self.label_blink_rate.setText(
            f"眨眼频率: {eye_metrics.get('blink_rate', 0):.1f} 次/分钟"
        )
        self.label_blink_count.setText(
            f"眨眼总数: {eye_metrics.get('blink_count', 0)} 次"
        )
        self.label_gaze_direction.setText(
            f"凝视方向: {eye_metrics.get('gaze_direction', 'center')}"
        )
        self.label_pupil_diameter.setText(
            f"瞳孔直径: {eye_metrics.get('pupil_diameter', 0):.2f} (估算)"
        )
        self.label_pupil_change.setText(
            f"瞳孔变化率: {eye_metrics.get('pupil_change', 0):+.1f} %"
        )
        
        # 更新凝视方向分布图
        gaze_direction = eye_metrics.get('gaze_direction', 'center')
        if gaze_direction in ['center', 'left', 'right', 'up', 'down', 
                            'left_up', 'right_up', 'left_down', 'right_down']:
            self.gaze_plot.update_data(gaze_direction)
            self.gaze_plot.refresh_plot()
        
        # 更新眨眼频率图表
        blink_rate = eye_metrics.get('blink_rate', 0)
        self.blink_chart.update_data(blink_rate, current_time)
        self.blink_chart.refresh_plot()
        
        # 更新面部动作单元
        aus = facial_metrics.get('action_units', {})
        self.label_au4.setText(f"AU4 (眉头紧锁): {aus.get('AU4', 0):.2f}")
        self.label_au12.setText(f"AU12 (微笑): {aus.get('AU12', 0):.2f}")
        self.label_au14.setText(f"AU14 (嘴角收紧): {aus.get('AU14', 0):.2f}")
        self.label_au15.setText(f"AU15 (嘴角下拉): {aus.get('AU15', 0):.2f}")
        self.label_au23.setText(f"AU23 (嘴唇紧抿): {aus.get('AU23', 0):.2f}")
        
        # 更新AU图表
        if hasattr(self, 'au_chart') and aus:
            self.au_chart.update_data(aus, current_time)
            self.au_chart.refresh_plot()
        
        # 更新头部运动指标
        head_pose = facial_metrics.get('head_pose', {})
        self.label_head_pose.setText(
            f"姿态: Pitch={head_pose.get('pitch', 0):.1f}° "
            f"Yaw={head_pose.get('yaw', 0):.1f}° "
            f"Roll={head_pose.get('roll', 0):.1f}°"
        )
        self.label_nod_freq.setText(
            f"点头频率: {facial_metrics.get('nod_frequency', 0):.1f} 次/分钟"
        )
        self.label_shake_freq.setText(
            f"摇头频率: {facial_metrics.get('shake_frequency', 0):.1f} 次/分钟"
        )
        
        # 嘴部微表情图表
        mouth_data = facial_metrics.get('mouth', {})
        mouth_intensity = mouth_data.get('intensity', 0)
        print(f"嘴部微表情强度: {mouth_intensity}")
        self.mouth_chart.update_data(mouth_intensity, current_time)
        self.mouth_chart.refresh_plot()
        
        # 语音特征
        pitch_data = audio_metrics.get('pitch', {})
        pause_data = audio_metrics.get('pause', {})
        current_energy = audio_metrics.get('energy', 0)
        abnormality_score = audio_metrics.get('abnormality_score', 0)
        
        # 更新语音指标文本
        self.label_pitch.setText(
            f"当前音调: {pitch_data.get('current_pitch', 0):.1f} Hz"
        )
        self.label_pitch_change.setText(
            f"音调变化: {pitch_data.get('pitch_change', 0):+.1f} Hz"
        )
        self.label_pause_count.setText(
            f"停顿次数: {pause_data.get('pause_count', 0)} 次/分钟"
        )
        self.label_pause_duration.setText(
            f"平均停顿: {pause_data.get('avg_pause_duration', 0):.2f} 秒"
        )
        
        # 更新语音图表
        if hasattr(self, 'pitch_chart'):
            current_pitch = pitch_data.get('current_pitch', 0)
            if current_pitch > 0:  # 只更新有效的音调值
                self.pitch_chart.update_data(current_pitch, current_time)
                self.pitch_chart.refresh_plot()
        
        if hasattr(self, 'energy_chart'):
            self.energy_chart.update_data(current_energy, current_time)
            self.energy_chart.refresh_plot()
        
        if hasattr(self, 'pause_chart'):
            pause_count = pause_data.get('pause_count', 0)
            self.pause_chart.update_data(pause_count, current_time)
            self.pause_chart.refresh_plot()
        
        if hasattr(self, 'audio_abnormality_chart'):
            self.audio_abnormality_chart.update_data(abnormality_score, current_time)
            self.audio_abnormality_chart.refresh_plot()
        
        # 更新肢体语言指标
        posture_change = body_metrics.get('posture_change', 0)
        arm_activity = body_metrics.get('arm_activity', 0)
        hand_to_face = body_metrics.get('hand_to_face', 0)
        shoulder_tension = body_metrics.get('shoulder_tension', 0)
        body_asymmetry = body_metrics.get('body_asymmetry', 0)
        barrier_gestures = body_metrics.get('barrier_gestures', 0)
        
        print(f"肢体动作数据: 姿势变化={posture_change:.2f}, 手臂活动={arm_activity:.2f}, 手接触面部={hand_to_face:.2f}")
        
        self.label_posture_change.setText(f"姿势变化: {posture_change:.2f}")
        self.label_arm_activity.setText(f"手臂活动: {arm_activity:.2f}")
        self.label_hand_to_face.setText(f"手接触面部: {hand_to_face:.2f}")
        self.label_shoulder_tension.setText(f"肩部紧张度: {shoulder_tension:.2f}")
        self.label_body_asymmetry.setText(f"身体不对称度: {body_asymmetry:.2f}")
        self.label_barrier_gestures.setText(f"防御姿势指数: {barrier_gestures:.2f}")
        
        # 更新肢体异常评分图表
        self.body_pose_chart.update_data(body_metrics.get('abnormality_score', 0), current_time)
        self.body_pose_chart.refresh_plot()
        
        # 更新肢体语言多通道图表
        channel_data = {
            'posture': posture_change,
            'arms': arm_activity,
            'face_touch': hand_to_face,
            'tension': shoulder_tension
        }
        print(f"更新肢体多通道图表: {channel_data}")
        self.body_multi_chart.update_all_channels(channel_data, current_time)
        self.body_multi_chart.refresh_plot()
        
        # 更新可信度图表
        credibility = judgment['credibility_score']
        self.credibility_chart.update_data(credibility, current_time)
        self.credibility_chart.refresh_plot()
        
        # 更新各模态评分图表
        modality_scores = judgment['modality_scores']
        for modality, score in modality_scores.items():
            if modality in ['eye', 'facial', 'audio', 'body']:
                label = {'eye': '眼部', 'facial': '面部', 'audio': '语音', 'body': '肢体'}[modality]
                self.modality_chart.update_data(label, score, current_time)
        
        self.modality_chart.refresh_plot()
    
    def update_health_labels(self, depression_analysis: dict, sudden_death_analysis: dict):
        """更新健康风险标签"""
        try:
            # 调试输出
            if not hasattr(self, '_health_update_count'):
                self._health_update_count = 0
            self._health_update_count += 1
            
            # 每10次输出一次调试信息
            if self._health_update_count == 1 or self._health_update_count % 10 == 0:
                print(f"[健康风险] 第{self._health_update_count}次更新:")
                print(f"  抑郁症: {depression_analysis.get('risk_level', '未知')} ({depression_analysis.get('risk_percentage', 0):.1f}%)")
                print(f"  猝死: {sudden_death_analysis.get('risk_level', '未知')} ({sudden_death_analysis.get('risk_percentage', 0):.1f}%)")
            
            # 更新抑郁症风险标签
            depression_percentage = depression_analysis.get('risk_percentage', 0)
            depression_level = depression_analysis.get('risk_level', '正常')
            
            # 根据风险等级设置颜色
            depression_colors = {
                '正常': 'green',
                '低风险': 'yellow', 
                '中风险': 'orange',
                '高风险': 'red'
            }
            depression_color = depression_colors.get(depression_level, 'green')
            
            self.label_depression_risk.setText(f'抑郁症风险: {depression_level} ({depression_percentage:.1f}%)')
            self.label_depression_risk.setStyleSheet(f'color: {depression_color}; font-weight: bold;')
            
            # 更新猝死风险标签
            sudden_death_percentage = sudden_death_analysis.get('risk_percentage', 0)
            sudden_death_level = sudden_death_analysis.get('risk_level', '正常')
            
            # 根据风险等级设置颜色
            sudden_death_colors = {
                '正常': 'green',
                '低风险': 'yellow',
                '中风险': 'orange', 
                '高风险': 'red'
            }
            sudden_death_color = sudden_death_colors.get(sudden_death_level, 'green')
            
            self.label_sudden_death_risk.setText(f'猝死风险: {sudden_death_level} ({sudden_death_percentage:.1f}%)')
            self.label_sudden_death_risk.setStyleSheet(f'color: {sudden_death_color}; font-weight: bold;')
            
            # 更新健康风险图表
            if hasattr(self, 'health_gauge_chart'):
                try:
                    self.health_gauge_chart.update_data(depression_percentage, sudden_death_percentage)
                except Exception as e:
                    if not hasattr(self, '_health_gauge_error_logged'):
                        print(f"[健康风险] 仪表盘图表更新错误: {e}")
                        self._health_gauge_error_logged = True
            
            if hasattr(self, 'health_trend_chart'):
                try:
                    self.health_trend_chart.update_data(depression_percentage, sudden_death_percentage)
                except Exception as e:
                    if not hasattr(self, '_health_trend_error_logged'):
                        print(f"[健康风险] 趋势图表更新错误: {e}")
                        self._health_trend_error_logged = True
            
            # 更新健康指标雷达图（需要从当前指标中获取数据）
            if hasattr(self, 'health_indicators_chart'):
                try:
                    # 从当前分析数据中获取指标分数
                    if hasattr(self, '_current_health_indicators'):
                        indicators = self._current_health_indicators
                        self.health_indicators_chart.update_data(
                            indicators.get('blink_score', 50),
                            indicators.get('gaze_score', 50),
                            indicators.get('facial_score', 50),
                            indicators.get('audio_score', 50),
                            indicators.get('body_score', 50),
                            indicators.get('heart_score', 50)
                        )
                except Exception as e:
                    if not hasattr(self, '_health_indicators_error_logged'):
                        print(f"[健康风险] 指标雷达图更新错误: {e}")
                        self._health_indicators_error_logged = True
            
            # 更新健康风险因素对比图
            if hasattr(self, 'health_factors_chart'):
                try:
                    if hasattr(self, '_current_health_indicators'):
                        indicators = self._current_health_indicators
                        self.health_factors_chart.update_data(
                            indicators.get('blink_score', 50),
                            indicators.get('gaze_score', 50),
                            indicators.get('facial_score', 50),
                            indicators.get('audio_score', 50),
                            indicators.get('body_score', 50),
                            indicators.get('heart_score', 50)
                        )
                except Exception as e:
                    if not hasattr(self, '_health_factors_error_logged'):
                        print(f"[健康风险] 因素对比图更新错误: {e}")
                        self._health_factors_error_logged = True
            
            # 强制刷新界面
            self.label_depression_risk.update()
            self.label_sudden_death_risk.update()
            
        except Exception as e:
            print(f"更新健康风险标签错误: {e}")
            import traceback
            traceback.print_exc()
            # 设置默认值
            self.label_depression_risk.setText('抑郁症风险: 正常 (0.0%)')
            self.label_depression_risk.setStyleSheet('color: green; font-weight: bold;')
            self.label_sudden_death_risk.setText('猝死风险: 正常 (0.0%)')
            self.label_sudden_death_risk.setStyleSheet('color: green; font-weight: bold;')
    
    # ==================== 视频分析功能 ====================
    
    def load_video_file(self):
        """加载视频文件"""
        try:
            file_path, _ = QFileDialog.getOpenFileName(
                self,
                "选择视频文件",
                "",
                "视频文件 (*.mp4 *.avi *.mov *.mkv *.flv *.wmv);;所有文件 (*.*)"
            )
            
            if not file_path:
                return
            
            print(f"[视频分析] 正在加载视频: {file_path}")
            
            # 创建视频分析器
            try:
                self.video_analyzer = VideoAnalyzer()
            except Exception as e:
                error_msg = f'初始化视频分析器失败:\n{str(e)}\n\n可能原因:\n• MediaPipe库未正确安装\n• 缺少必要的依赖项'
                print(f"[视频分析错误] {error_msg}")
                QMessageBox.critical(self, '初始化失败', error_msg)
                import traceback
                traceback.print_exc()
                return
            
            if self.video_analyzer.load_video(file_path):
                # 更新UI
                duration = self.video_analyzer.duration
                fps = self.video_analyzer.fps
                total_frames = self.video_analyzer.total_frames
                
                minutes = int(duration // 60)
                seconds = int(duration % 60)
                
                self.label_video_info.setText(
                    f"视频: {os.path.basename(file_path)} | "
                    f"时长: {minutes}:{seconds:02d} | "
                    f"帧率: {fps:.2f} FPS | "
                    f"总帧数: {total_frames}"
                )
                
                # 启用分析按钮
                self.btn_analyze_video.setEnabled(True)
                self.slider_video_timeline.setMaximum(total_frames - 1)
                
                # 显示第一帧
                frame = self.video_analyzer.get_frame(0)
                if frame is not None:
                    self.display_video_frame(frame)
                
                print("[视频分析] 视频加载完成")
            else:
                QMessageBox.warning(self, '错误', '无法加载视频文件\n\n请确保:\n• 视频文件未损坏\n• 视频格式被支持\n• 文件路径正确')
        
        except Exception as e:
            error_msg = f'加载视频时发生错误:\n{str(e)}'
            print(f"[视频分析错误] {error_msg}")
            QMessageBox.critical(self, '加载失败', error_msg)
            import traceback
            traceback.print_exc()
    
    def start_video_analysis(self):
        """开始分析视频（使用多线程）"""
        if not self.video_analyzer:
            return
        
        # 确认操作
        reply = QMessageBox.question(
            self,
            '确认分析',
            f'即将开始分析视频（时长: {int(self.video_analyzer.duration)}秒）\n'
            f'分析可能需要较长时间，是否继续？',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        # 禁用按钮
        self.btn_analyze_video.setEnabled(False)
        self.btn_load_video.setEnabled(False)
        
        # 显示进度条
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # 创建并启动分析线程
        self.video_analysis_thread = VideoAnalysisThread(self.video_analyzer)
        
        # 连接信号
        self.video_analysis_thread.progress_signal.connect(self.on_video_analysis_progress)
        self.video_analysis_thread.finished_signal.connect(self.on_video_analysis_finished)
        self.video_analysis_thread.error_signal.connect(self.on_video_analysis_error)
        
        # 启动线程
        print("[视频分析] 启动分析线程...")
        self.video_analysis_thread.start()
    
    def on_video_analysis_progress(self, current, total):
        """视频分析进度更新"""
        try:
            progress = int((current / total) * 100)
            self.progress_bar.setValue(progress)
        except Exception as e:
            print(f"[视频分析] 进度更新错误: {e}")
    
    def on_video_analysis_finished(self, success):
        """视频分析完成"""
        # 隐藏进度条
        self.progress_bar.setVisible(False)
        
        # 重新启用按钮
        self.btn_analyze_video.setEnabled(True)
        self.btn_load_video.setEnabled(True)
        
        if success:
            try:
                # 获取事件并显示在时间轴
                events = self.video_analyzer.get_timeline_events()
                self.timeline_widget.set_duration(self.video_analyzer.duration)
                self.timeline_widget.set_events(events)
                
                # 启用播放和报告生成
                self.btn_play_pause.setEnabled(True)
                self.slider_video_timeline.setEnabled(True)
                self.btn_generate_video_report.setEnabled(True)
                
                # 跳转到第一个可疑时间段
                suspicious_periods = self.video_analyzer.get_suspicious_periods()
                if suspicious_periods:
                    first_suspicious = suspicious_periods[0]
                    first_time = first_suspicious.get('start_time', 0)
                    self.jump_to_video_time(first_time)
                
                QMessageBox.information(
                    self,
                    '分析完成',
                    f'视频分析完成！\n\n'
                    f'检测到 {len(events)} 个异常事件\n'
                    f'可疑时间段: {len(suspicious_periods)} 个\n\n'
                    f'点击时间轴上的事件标记可跳转到对应时刻'
                )
            except Exception as e:
                print(f"[视频分析] 处理结果时出错: {e}")
                import traceback
                traceback.print_exc()
                QMessageBox.warning(self, '警告', f'分析完成但处理结果时出错:\n{str(e)}')
        else:
            QMessageBox.warning(self, '错误', '视频分析失败，请查看终端输出')
        
        # 清理线程
        if self.video_analysis_thread:
            self.video_analysis_thread.wait()
            self.video_analysis_thread = None
    
    def on_video_analysis_error(self, error_msg):
        """视频分析出错"""
        # 隐藏进度条
        self.progress_bar.setVisible(False)
        
        # 重新启用按钮
        self.btn_analyze_video.setEnabled(True)
        self.btn_load_video.setEnabled(True)
        
        # 显示错误信息
        QMessageBox.critical(self, '分析失败', f'视频分析过程中发生错误:\n{error_msg}')
        
        # 清理线程
        if self.video_analysis_thread:
            self.video_analysis_thread.wait()
            self.video_analysis_thread = None
    
    def toggle_video_playback(self):
        """切换视频播放/暂停"""
        if not self.video_analyzer:
            return
        
        self.video_playing = not self.video_playing
        
        if self.video_playing:
            # 开始播放
            self.btn_play_pause.setText('⏸ 暂停')
            if not self.video_timer:
                self.video_timer = QTimer()
                self.video_timer.timeout.connect(self.play_next_frame)
            
            # 根据视频帧率设置定时器间隔
            interval = int(1000 / self.video_analyzer.fps) if self.video_analyzer.fps > 0 else 33
            self.video_timer.start(interval)
        else:
            # 暂停播放
            self.btn_play_pause.setText('▶ 播放')
            if self.video_timer:
                self.video_timer.stop()
    
    def play_next_frame(self):
        """播放下一帧（优化版）"""
        if not self.video_analyzer:
            return
        
        # 获取下一帧
        next_index = self.video_analyzer.current_frame_index + 1
        
        if next_index >= self.video_analyzer.total_frames:
            # 播放结束
            self.video_playing = False
            self.btn_play_pause.setText('▶ 播放')
            if self.video_timer:
                self.video_timer.stop()
            return
        
        # 显示下一帧
        frame = self.video_analyzer.get_frame(next_index)
        if frame is not None:
            self.display_video_frame(frame)
            
            # 更新时间轴
            current_time = self.video_analyzer.get_frame_time(next_index)
            self.timeline_widget.set_current_time(current_time)
            
            # 阻止valueChanged信号触发，避免循环和卡顿
            self.slider_video_timeline.blockSignals(True)
            self.slider_video_timeline.setValue(next_index)
            self.slider_video_timeline.blockSignals(False)
            
            self.update_video_time_label(current_time)
            
            # 每3帧更新一次数据面板，降低更新频率避免卡顿
            if next_index % 3 == 0:
                self.update_panels_at_time(current_time)
    
    def on_slider_pressed(self):
        """滑块按下时"""
        self.is_slider_dragging = True
        # 如果正在播放，暂停播放
        if self.video_playing:
            self.video_playing = False
            if self.video_timer:
                self.video_timer.stop()
    
    def on_slider_released(self):
        """滑块释放时"""
        self.is_slider_dragging = False
        # 跳转到指定帧
        frame_index = self.slider_video_timeline.value()
        self.seek_video(frame_index)
    
    def on_slider_value_changed(self, value):
        """滑块值改变时（只更新时间显示，不加载帧）"""
        if not self.video_analyzer or not self.is_slider_dragging:
            return
        
        # 拖动时只更新时间标签，不加载视频帧（避免卡顿）
        current_time = self.video_analyzer.get_frame_time(value)
        self.update_video_time_label(current_time)
    
    def seek_video(self, frame_index):
        """跳转到指定帧"""
        if not self.video_analyzer:
            return
        
        frame = self.video_analyzer.get_frame(frame_index)
        if frame is not None:
            self.display_video_frame(frame)
            
            # 更新时间轴
            current_time = self.video_analyzer.get_frame_time(frame_index)
            self.timeline_widget.set_current_time(current_time)
            self.update_video_time_label(current_time)
            
            # 更新数据面板
            self.update_panels_at_time(current_time)
    
    def jump_to_video_time(self, timestamp):
        """跳转到指定时间（秒）"""
        if not self.video_analyzer:
            return
        
        # 计算帧索引
        frame_index = int(timestamp * self.video_analyzer.fps)
        frame_index = max(0, min(frame_index, self.video_analyzer.total_frames - 1))
        
        # 跳转
        frame = self.video_analyzer.get_frame(frame_index)
        if frame is not None:
            self.display_video_frame(frame)
            
            # 更新UI
            self.timeline_widget.set_current_time(timestamp)
            self.slider_video_timeline.setValue(frame_index)
            self.update_video_time_label(timestamp)
            
            # 更新数据面板
            self.update_panels_at_time(timestamp)
            
            print(f"[视频分析] 跳转到 {int(timestamp//60):02d}:{int(timestamp%60):02d}")
    
    def display_video_frame(self, frame):
        """显示视频帧（优化版）"""
        try:
            # 转换为RGB
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame_rgb.shape
            bytes_per_line = ch * w
            
            # 创建QImage（使用 copy() 避免内存问题）
            qt_image = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888).copy()
            
            # 缩放到合适大小（使用FastTransformation提高速度）
            pixmap = QPixmap.fromImage(qt_image)
            scaled_pixmap = pixmap.scaled(
                self.video_display_label.width(),
                self.video_display_label.height(),
                Qt.KeepAspectRatio,
                Qt.FastTransformation  # 使用快速变换，提高播放流畅度
            )
            
            self.video_display_label.setPixmap(scaled_pixmap)
        except Exception as e:
            print(f"[视频分析] 显示帧错误: {e}")
    
    def update_video_time_label(self, timestamp):
        """更新视频时间标签"""
        if not self.video_analyzer:
            return
        
        current_min = int(timestamp // 60)
        current_sec = int(timestamp % 60)
        total_min = int(self.video_analyzer.duration // 60)
        total_sec = int(self.video_analyzer.duration % 60)
        
        self.label_video_time.setText(
            f'{current_min:02d}:{current_sec:02d} / {total_min:02d}:{total_sec:02d}'
        )
    
    def update_panels_at_time(self, timestamp):
        """更新所有数据面板到指定时间"""
        if not self.video_analyzer:
            return
        
        # 获取该时间的分析结果
        result = self.video_analyzer.get_analysis_result_at_time(timestamp)
        
        if result:
            eye_metrics = result.get('eye_metrics', {})
            facial_metrics = result.get('facial_metrics', {})
            audio_metrics = result.get('audio_metrics', {})
            body_metrics = result.get('body_metrics', {})
            judgment = result.get('judgment', {})
            
            # 调用现有的GUI更新方法
            self.update_gui_elements(
                eye_metrics, facial_metrics, audio_metrics, body_metrics, judgment
            )
    
    def generate_video_report(self):
        """生成视频分析报告"""
        if not self.video_analyzer:
            return
        
        # 选择保存路径
        default_filename = f"视频分析报告_{int(time.time())}.pdf"
        save_path, _ = QFileDialog.getSaveFileName(
            self,
            "保存视频分析报告",
            default_filename,
            "PDF文件 (*.pdf)"
        )
        
        if not save_path:
            return
        
        print("[视频报告] 开始生成报告...")
        
        # 准备报告数据
        suspicious_periods = self.video_analyzer.get_suspicious_periods(10)
        
        # 获取综合指标（使用分析结果中的平均值或最后值）
        if self.video_analyzer.analysis_results:
            last_result = self.video_analyzer.analysis_results[-1]
            
            # 计算平均指标
            avg_eye = self._calculate_average_metrics('eye_metrics')
            avg_facial = self._calculate_average_metrics('facial_metrics')
            avg_body = self._calculate_average_metrics('body_metrics')
            avg_heart = self._calculate_average_metrics('heart_metrics')
            avg_judgment = last_result.get('judgment', {})
        else:
            avg_eye = {}
            avg_facial = {}
            avg_body = {}
            avg_heart = {}
            avg_judgment = {}
        
        report_data = {
            'eye_metrics': avg_eye,
            'facial_metrics': avg_facial,
            'audio_metrics': {},  # 视频可能没有音频
            'body_metrics': avg_body,
            'heart_metrics': avg_heart,
            'judgment_result': avg_judgment,
            'timeline_analysis': suspicious_periods,
            'health_analysis': {}  # 可选
        }
        
        # 视频信息
        video_info = {
            'path': self.video_analyzer.video_path,
            'duration': self.video_analyzer.duration,
            'fps': self.video_analyzer.fps,
            'total_frames': self.video_analyzer.total_frames
        }
        
        # 生成PDF
        generator = VideoPDFGenerator()
        success = generator.generate_report(report_data, save_path, video_info)
        
        if success:
            QMessageBox.information(
                self,
                '成功',
                f'视频分析报告已生成！\n\n'
                f'文件位置：{save_path}\n\n'
                f'报告包含：\n'
                f'• 视频文件信息\n'
                f'• 研判结果与可信度评分\n'
                f'• 各模块详细检测数据\n'
                f'• 前10个最可疑时间段（视频时间）\n'
                f'• 判断依据（含{len(generator.references_used)}篇学术文献）'
            )
            print(f"[视频报告] 生成成功，引用文献数：{len(generator.references_used)}")
        else:
            QMessageBox.warning(self, '错误', '报告生成失败，请查看终端输出')
    
    def _calculate_average_metrics(self, metric_type):
        """计算平均指标"""
        if not self.video_analyzer or not self.video_analyzer.analysis_results:
            return {}
        
        # 收集所有结果
        all_metrics = [r.get(metric_type, {}) for r in self.video_analyzer.analysis_results]
        
        if not all_metrics:
            return {}
        
        # 计算数值型指标的平均值
        avg_metrics = {}
        
        # 获取所有键
        all_keys = set()
        for m in all_metrics:
            if isinstance(m, dict):
                all_keys.update(m.keys())
        
        for key in all_keys:
            values = []
            for m in all_metrics:
                if isinstance(m, dict) and key in m:
                    val = m[key]
                    # 只处理数值型数据
                    if isinstance(val, (int, float)):
                        values.append(val)
                    elif isinstance(val, dict):
                        # 对于嵌套字典，递归处理
                        avg_metrics[key] = m[key]  # 暂时直接使用第一个值
            
            if values:
                avg_metrics[key] = sum(values) / len(values)
        
        return avg_metrics
    
    def update_sentences_display(self):
        """更新语句显示区域"""
        try:
            if not hasattr(self, 'sentence_analyzer') or not hasattr(self, 'sentences_display'):
                return
            
            # 获取所有句子
            sentences = self.sentence_analyzer.get_all_sentences()
            
            # 更新句子计数
            if hasattr(self, 'label_sentence_count'):
                self.label_sentence_count.setText(f'已识别句子: {len(sentences)} 句')
            
            # 更新显示内容（只显示最新的10句）
            if sentences:
                display_text = ""
                recent_sentences = list(sentences)[-10:]  # 最新10句
                
                for i, sentence in enumerate(recent_sentences, 1):
                    time_str = sentence.get('start_time_str', '--:--:--')
                    content = sentence.get('content', '[识别中...]')
                    emotion = sentence.get('emotion', '未知')
                    duration = sentence.get('duration', 0)
                    
                    display_text += f"【{time_str}】({duration:.1f}秒) {emotion}\n"
                    display_text += f"  {content}\n\n"
                
                self.sentences_display.setPlainText(display_text)
                
                # 自动滚动到底部
                scrollbar = self.sentences_display.verticalScrollBar()
                scrollbar.setValue(scrollbar.maximum())
            
        except Exception as e:
            print(f"更新语句显示错误: {e}")
    
    def clear_sentences(self):
        """清空语句记录"""
        try:
            if hasattr(self, 'sentence_analyzer'):
                self.sentence_analyzer.sentences.clear()
                self.sentence_analyzer.current_sentence = None
                self.sentence_analyzer.is_speaking = False
                print("[语句] 已清空语句记录")
            
            if hasattr(self, 'sentences_display'):
                self.sentences_display.clear()
            
            if hasattr(self, 'label_sentence_count'):
                self.label_sentence_count.setText('已识别句子: 0 句')
            
            QMessageBox.information(self, '成功', '语句记录已清空')
            
        except Exception as e:
            print(f"清空语句记录错误: {e}")
            QMessageBox.warning(self, '错误', f'清空失败: {e}')
    
    def on_alert(self, timestamp, alert_type, severity):
        """
        处理实时异常提醒
        
        Args:
            timestamp: 时间戳
            alert_type: 提醒类型
            severity: 严重程度
        """
        # 在状态栏显示提醒
        severity_symbol = {'高': '🔴', '中': '🟡', '低': '🟢'}.get(severity, '⚪')
        message = f'{severity_symbol} [{timestamp}] {alert_type}'
        self.statusBar.showMessage(message, 5000)  # 显示5秒
        
        # 打印到控制台
        print(f'[实时提醒] {message}')


def main():
    """主函数"""
    app = QApplication(sys.argv)
    window = LieDetectionGUI()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()

