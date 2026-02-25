# -*- coding: utf-8 -*-
"""
测试视频分析多线程功能
"""

import sys
from PyQt5.QtWidgets import QApplication, QMainWindow, QProgressBar, QVBoxLayout, QWidget, QPushButton, QLabel
from PyQt5.QtCore import QThread, pyqtSignal
import time


class TestThread(QThread):
    """测试工作线程"""
    
    progress_signal = pyqtSignal(int, int)
    finished_signal = pyqtSignal(bool)
    
    def __init__(self):
        super().__init__()
        self.is_running = True
    
    def run(self):
        """模拟耗时任务"""
        total = 100
        for i in range(total):
            if not self.is_running:
                break
            
            # 模拟处理
            time.sleep(0.05)  # 50ms
            
            # 发送进度
            self.progress_signal.emit(i + 1, total)
        
        # 完成
        if self.is_running:
            self.finished_signal.emit(True)
    
    def stop(self):
        self.is_running = False


class TestWindow(QMainWindow):
    """测试窗口"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("多线程测试")
        self.setGeometry(100, 100, 400, 200)
        
        # 创建UI
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # 标签
        self.label = QLabel("点击按钮开始测试")
        layout.addWidget(self.label)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        layout.addWidget(self.progress_bar)
        
        # 按钮
        self.btn_start = QPushButton("开始测试")
        self.btn_start.clicked.connect(self.start_test)
        layout.addWidget(self.btn_start)
        
        # 线程
        self.test_thread = None
    
    def start_test(self):
        """开始测试"""
        print("[测试] 开始...")
        
        # 禁用按钮
        self.btn_start.setEnabled(False)
        self.label.setText("测试进行中...")
        self.progress_bar.setValue(0)
        
        # 创建并启动线程
        self.test_thread = TestThread()
        self.test_thread.progress_signal.connect(self.on_progress)
        self.test_thread.finished_signal.connect(self.on_finished)
        self.test_thread.start()
    
    def on_progress(self, current, total):
        """进度更新"""
        progress = int((current / total) * 100)
        self.progress_bar.setValue(progress)
        self.label.setText(f"进度: {current}/{total} ({progress}%)")
        print(f"[进度] {current}/{total}")
    
    def on_finished(self, success):
        """完成"""
        print("[测试] 完成！")
        self.label.setText("测试完成！界面保持响应。")
        self.btn_start.setEnabled(True)
        
        # 清理线程
        if self.test_thread:
            self.test_thread.wait()
            self.test_thread = None


def main():
    app = QApplication(sys.argv)
    window = TestWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()


