"""
"AI心鉴"心理情绪感知与陈述可信度研判系统 - 主程序入口

项目说明:
本系统通过分析多种生理与行为特征来辅助研判被测者的心理情绪状态和陈述可信度。
所有分析指标均基于已发表的学术论文。

学术依据：
1. Ekman, P., & Friesen, W. V. (1978). Facial Action Coding System (FACS)
2. Porter, S., & Ten Brinke, L. (2008). Reading between the lies
3. Vrij, A. (2008). Detecting lies and deceit: Pitfalls and opportunities
4. DePaulo, B. M., et al. (2003). Cues to deception
5. Mann, S., Vrij, A., & Bull, R. (2002). Suspects, lies, and videotape

重要声明：
根据 Bond & DePaulo (2006) 的研究，人类测谎的准确率仅略高于随机猜测（约54%）。
本系统应作为辅助工具使用，不应作为唯一或绝对的判断依据。
"""

import sys
import os

# 确保所有模块可以被导入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMessageBox, QSplashScreen
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QFont
import gui


def check_dependencies():
    """
    检查系统依赖
    
    Returns:
        Tuple[bool, str]: (是否成功, 错误信息)
    """
    missing_packages = []
    
    try:
        import cv2
    except ImportError:
        missing_packages.append('opencv-python')
    
    try:
        import mediapipe
    except ImportError:
        missing_packages.append('mediapipe')
    
    try:
        from PyQt5 import QtWidgets
    except ImportError:
        missing_packages.append('PyQt5')
    
    try:
        import matplotlib
    except ImportError:
        missing_packages.append('matplotlib')
    
    try:
        import numpy
    except ImportError:
        missing_packages.append('numpy')
    
    try:
        import librosa
    except ImportError:
        missing_packages.append('librosa')
    
    try:
        import pyaudio
    except ImportError:
        missing_packages.append('pyaudio')
    
    if missing_packages:
        error_msg = (
            f"缺少以下依赖包：{', '.join(missing_packages)}\n\n"
            f"请运行以下命令安装：\n"
            f"pip install {' '.join(missing_packages)}"
        )
        return False, error_msg
    
    return True, ""


def show_welcome_message(app):
    """
    显示欢迎信息
    
    Args:
        app: QApplication实例
    """
    msg = QMessageBox()
    msg.setWindowTitle('欢迎使用')
    msg.setIcon(QMessageBox.Information)
    msg.setText('AI心鉴多模态情感分析研判系统')
    msg.setInformativeText(
        '本系统基于多项学术研究，通过分析眼部行为、面部表情和语音特征\n'
        '来辅助研判被测者的心理情绪状态和陈述可信度。\n\n'
        '重要提示：\n'
        '• 系统仅供辅助参考，不应作为唯一判断依据\n'
        '• 请确保摄像头和麦克风已正确连接\n'
        '• 建议在良好的光线条件下使用\n'
        '• 被测者应正面对摄像头，距离适中\n\n'
        '学术依据：Ekman (1978), Vrij (2008), Porter (2008), DePaulo (2003)\n\n'
        '点击"确定"开始使用。'
    )
    msg.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
    msg.setDefaultButton(QMessageBox.Ok)
    
    # 设置字体
    font = QFont('Arial', 10)
    msg.setFont(font)
    
    result = msg.exec_()
    
    return result == QMessageBox.Ok


def main():
    """主函数"""
    # 创建应用
    app = QApplication(sys.argv)
    app.setApplicationName('AI心鉴多模态情感分析研判系统')
    app.setStyle('Fusion')
    
    # 检查依赖
    success, error_msg = check_dependencies()
    if not success:
        QMessageBox.critical(None, '依赖检查失败', error_msg)
        return 1
    
    # 显示欢迎信息
    if not show_welcome_message(app):
        return 0
    
    try:
        # 创建并显示主窗口
        window = gui.LieDetectionGUI()
        window.show()
        
        # 运行应用
        return app.exec_()
        
    except Exception as e:
        QMessageBox.critical(None, '错误', f'程序运行出错：\n{str(e)}')
        import traceback
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())

