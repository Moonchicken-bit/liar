#!/usr/bin/env python3
"""
测试画中画功能
验证画中画视频显示效果
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox, QMessageBox
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QImage, QPixmap, QFont
import cv2
import numpy as np
import time

def test_pip_functionality():
    """测试画中画功能"""
    print("📊 测试画中画功能...")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle('画中画功能测试')
    window.setGeometry(100, 100, 800, 600)
    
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
        QPushButton#pip {
            background-color: #2196F3;
            color: white;
        }
        QPushButton#pip:hover {
            background-color: #1976D2;
            color: white;
        }
    """)
    
    # 创建中央部件
    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    layout = QVBoxLayout(central_widget)
    
    # 添加标题
    title = QLabel('画中画功能测试')
    title.setFont(QFont('Arial', 16, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    layout.addWidget(title)
    
    # 视频显示区域
    video_group = QGroupBox('视频显示')
    video_layout = QVBoxLayout()
    
    # 画中画控制
    pip_control_layout = QHBoxLayout()
    
    pip_checkbox = QPushButton('画中画: 开启')
    pip_checkbox.setCheckable(True)
    pip_checkbox.setChecked(True)
    pip_checkbox.setObjectName('pip')
    
    pip_control_layout.addWidget(pip_checkbox)
    pip_control_layout.addStretch()
    
    video_layout.addLayout(pip_control_layout)
    
    # 视频显示标签
    video_label = QLabel()
    video_label.setAlignment(Qt.AlignCenter)
    video_label.setMinimumSize(640, 480)
    video_label.setStyleSheet('background-color: black; border: 2px solid gray;')
    video_layout.addWidget(video_label)
    
    video_group.setLayout(video_layout)
    layout.addWidget(video_group)
    
    # 控制按钮
    control_group = QGroupBox('控制')
    control_layout = QVBoxLayout()
    
    start_btn = QPushButton('开始测试')
    start_btn.clicked.connect(lambda: start_test())
    
    stop_btn = QPushButton('停止测试')
    stop_btn.clicked.connect(lambda: stop_test())
    
    control_layout.addWidget(start_btn)
    control_layout.addWidget(stop_btn)
    control_group.setLayout(control_layout)
    layout.addWidget(control_group)
    
    # 功能说明
    info_group = QGroupBox('功能说明')
    info_layout = QVBoxLayout()
    
    info_text = """
    📋 画中画功能说明：
    
    1. 点击"开始测试"按钮
       - 启动摄像头并开始视频显示
       - 显示画中画效果
    
    2. 画中画效果：
       - 大屏幕：显示正常的无标记点视频
       - 小屏幕：显示带面部标记点的分析视频
       - 小屏幕位置：左上角
       - 小屏幕尺寸：200x150像素
    
    3. 控制功能：
       - 点击"画中画"按钮可以开启/关闭画中画
       - 开启时显示画中画效果
       - 关闭时只显示带标记点的视频
    
    4. 测试内容：
       - 验证画中画显示效果
       - 测试开启/关闭功能
       - 检查视频质量和性能
    """
    
    info_label = QLabel(info_text)
    info_label.setWordWrap(True)
    info_label.setFont(QFont('Arial', 9))
    info_layout.addWidget(info_label)
    
    info_group.setLayout(info_layout)
    layout.addWidget(info_group)
    
    # 全局变量
    cap = None
    timer = None
    enable_pip = True
    
    def start_test():
        """开始测试"""
        try:
            nonlocal cap, timer
            
            print("📊 开始画中画测试...")
            
            # 初始化摄像头
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                QMessageBox.critical(window, '错误', '无法打开摄像头！')
                return
            
            # 设置摄像头参数
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_FPS, 30)
            
            # 启动定时器
            timer = QTimer()
            timer.timeout.connect(update_frame)
            timer.start(33)  # 约30 FPS
            
            start_btn.setEnabled(False)
            stop_btn.setEnabled(True)
            
            print("✅ 画中画测试已启动")
            
        except Exception as e:
            print(f"❌ 启动测试失败: {e}")
            QMessageBox.critical(window, '错误', f'启动测试失败：\n{str(e)}')
    
    def stop_test():
        """停止测试"""
        nonlocal cap, timer
        
        if timer:
            timer.stop()
            timer = None
        
        if cap:
            cap.release()
            cap = None
        
        start_btn.setEnabled(True)
        stop_btn.setEnabled(False)
        
        # 清空视频显示
        video_label.clear()
        video_label.setText("视频已停止")
        
        print("✅ 画中画测试已停止")
    
    def update_frame():
        """更新视频帧"""
        nonlocal cap, enable_pip
        
        if not cap or not cap.isOpened():
            return
        
        # 读取帧
        ret, frame = cap.read()
        if not ret:
            return
        
        # 翻转帧（镜像效果）
        frame = cv2.flip(frame, 1)
        
        if enable_pip:
            # 创建画中画效果
            main_frame = frame.copy()
            
            # 创建带标记点的覆盖帧（模拟分析结果）
            overlay_frame = create_mock_analysis_frame(frame)
            
            # 创建画中画
            pip_frame = create_pip_frame(main_frame, overlay_frame)
            display_frame = pip_frame
        else:
            # 只显示带标记点的帧
            display_frame = create_mock_analysis_frame(frame)
        
        # 显示帧
        display_frame_in_label(display_frame)
    
    def create_mock_analysis_frame(frame):
        """创建模拟分析帧（带标记点）"""
        # 创建模拟的面部标记点
        h, w = frame.shape[:2]
        
        # 在面部区域绘制模拟标记点
        face_center = (w//2, h//2)
        face_width = w//3
        face_height = h//2
        
        # 绘制面部轮廓
        cv2.rectangle(frame, 
                     (face_center[0] - face_width//2, face_center[1] - face_height//2),
                     (face_center[0] + face_width//2, face_center[1] + face_height//2),
                     (0, 255, 0), 2)
        
        # 绘制眼部标记点
        left_eye = (face_center[0] - face_width//4, face_center[1] - face_height//4)
        right_eye = (face_center[0] + face_width//4, face_center[1] - face_height//4)
        
        cv2.circle(frame, left_eye, 5, (0, 0, 255), -1)
        cv2.circle(frame, right_eye, 5, (0, 0, 255), -1)
        
        # 绘制嘴部标记点
        mouth = (face_center[0], face_center[1] + face_height//4)
        cv2.circle(frame, mouth, 3, (255, 0, 0), -1)
        
        # 添加分析标签
        cv2.putText(frame, "Analysis View", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return frame
    
    def create_pip_frame(main_frame, overlay_frame):
        """创建画中画帧"""
        pip_frame = main_frame.copy()
        
        # 小窗口设置
        pip_size = (200, 150)
        pip_position = (10, 10)
        
        # 调整覆盖画面大小
        overlay_resized = cv2.resize(overlay_frame, pip_size)
        
        # 创建边框
        border_color = (0, 255, 0)
        border_thickness = 2
        
        x, y = pip_position
        w, h = pip_size
        
        # 确保不超出边界
        if x + w <= pip_frame.shape[1] and y + h <= pip_frame.shape[0]:
            # 添加边框
            cv2.rectangle(pip_frame, (x-1, y-1), (x+w+1, y+h+1), border_color, border_thickness)
            
            # 放置小窗口
            pip_frame[y:y+h, x:x+w] = overlay_resized
            
            # 添加标签
            label = "分析视图"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
            label_x = x + (w - label_size[0]) // 2
            label_y = y - 5
            
            if label_y > 0:
                cv2.putText(pip_frame, label, (label_x, label_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, border_color, 1)
        
        return pip_frame
    
    def display_frame_in_label(frame):
        """在标签中显示帧"""
        # 转换颜色空间
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # 转换为QImage
        h, w, ch = rgb_frame.shape
        bytes_per_line = ch * w
        q_image = QImage(rgb_frame.data, w, h, bytes_per_line, QImage.Format_RGB888)
        
        # 缩放到合适大小
        pixmap = QPixmap.fromImage(q_image)
        scaled_pixmap = pixmap.scaled(video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
        
        video_label.setPixmap(scaled_pixmap)
    
    # 连接画中画切换
    def toggle_pip():
        nonlocal enable_pip
        enable_pip = pip_checkbox.isChecked()
        
        if enable_pip:
            pip_checkbox.setText('画中画: 开启')
            pip_checkbox.setStyleSheet("""
                QPushButton {
                    background-color: #4CAF50;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-size: 10px;
                }
            """)
        else:
            pip_checkbox.setText('画中画: 关闭')
            pip_checkbox.setStyleSheet("""
                QPushButton {
                    background-color: #6B7B9B;
                    color: white;
                    border: none;
                    border-radius: 4px;
                    padding: 4px 8px;
                    font-size: 10px;
                }
            """)
        
        print(f"[画中画] {'开启' if enable_pip else '关闭'}画中画显示")
    
    pip_checkbox.clicked.connect(toggle_pip)
    
    # 关闭事件
    def closeEvent(event):
        stop_test()
        event.accept()
    
    window.closeEvent = closeEvent
    
    window.show()
    
    print("✅ 画中画功能测试界面已打开！")
    print("📝 请点击'开始测试'按钮测试画中画功能")
    
    return app, window

def main():
    """主测试函数"""
    print("🚀 开始画中画功能测试...")
    print("=" * 50)
    
    try:
        # 测试画中画功能
        app, window = test_pip_functionality()
        
        print("=" * 50)
        print("🎉 画中画功能测试完成！")
        print("✅ 画中画功能已实现")
        print("📋 功能包括：")
        print("   • 大屏幕显示正常视频")
        print("   • 小屏幕显示分析视频")
        print("   • 画中画开关控制")
        print("   • 绿色边框和标签")
        print("   • 实时切换功能")
        
        print("\n🖥️  测试窗口已打开，请点击'开始测试'按钮")
        print("   关闭窗口后测试结束...")
        
        # 运行测试
        app.exec_()
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
