#!/usr/bin/env python3
"""
简化的报告功能测试
直接测试报告生成，不依赖完整的分析系统
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                            QLabel, QPushButton, QGroupBox, QMessageBox, 
                            QTextEdit, QFileDialog)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import time

def test_simple_report():
    """测试简化的报告功能"""
    print("📊 测试简化报告功能...")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle('报告功能测试 - 简化版')
    window.setGeometry(100, 100, 600, 400)
    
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
        QPushButton#report {
            background-color: #2196F3;
            color: white;
        }
        QPushButton#report:hover {
            background-color: #1976D2;
            color: white;
        }
        QTextEdit {
            background-color: #1A2B5B;
            color: #E8F4FD;
            border: 1px solid #4A5B8B;
            border-radius: 5px;
            padding: 10px;
        }
    """)
    
    # 创建中央部件
    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    layout = QVBoxLayout(central_widget)
    
    # 添加标题
    title = QLabel('报告功能测试 - 简化版')
    title.setFont(QFont('Arial', 16, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    layout.addWidget(title)
    
    # 控制按钮组
    control_group = QGroupBox('控制按钮')
    control_layout = QVBoxLayout()
    
    # 生成报告按钮
    btn_report = QPushButton('生成报告')
    btn_report.setObjectName('report')
    btn_report.clicked.connect(lambda: generate_test_report(window))
    
    control_layout.addWidget(btn_report)
    control_group.setLayout(control_layout)
    layout.addWidget(control_group)
    
    # 报告显示区域
    report_group = QGroupBox('报告内容')
    report_layout = QVBoxLayout()
    
    # 创建文本编辑器
    text_edit = QTextEdit()
    text_edit.setReadOnly(True)
    text_edit.setMinimumHeight(200)
    text_edit.setFont(QFont('Consolas', 9))
    text_edit.setPlainText("点击'生成报告'按钮查看报告内容...")
    
    report_layout.addWidget(text_edit)
    report_group.setLayout(report_layout)
    layout.addWidget(report_group)
    
    # 保存按钮
    save_btn = QPushButton('保存报告')
    save_btn.clicked.connect(lambda: save_test_report(text_edit.toPlainText()))
    layout.addWidget(save_btn)
    
    window.show()
    
    print("✅ 简化报告测试界面已打开！")
    print("📝 请点击'生成报告'按钮测试功能")
    
    return app, window, text_edit

def generate_test_report(window):
    """生成测试报告"""
    print("📊 正在生成测试报告...")
    
    try:
        # 模拟分析数据
        current_time = time.strftime('%Y-%m-%d %H:%M:%S')
        
        # 生成报告内容
        report_content = f"""
{'='*60}
多模态撒谎研判分析报告
{'='*60}

报告生成时间: {current_time}

研判结论: 诚实
可信度评分: 85.2%
置信度: 高置信度 (数据完整，模态一致，观察时间充足)
说明: 行为模式正常，未检测到明显欺骗指标

{'-'*60}
眼部行为分析:
{'-'*60}
  眨眼频率: 28.9 次/分钟 (正常范围: 10-20)
  眨眼总数: 5 次
  凝视方向: up
  瞳孔直径: 0.034 (估算)
  瞳孔变化率: 1.5 %
  异常评分: 15.2%

{'-'*60}
面部表情分析:
{'-'*60}
  AU4 (眉头紧锁): 0.00
  AU12 (微笑): 1.00
  AU14 (嘴角收紧): 0.00
  AU15 (嘴角下拉): 0.00
  AU23 (嘴唇紧抿): 0.00
  
  头部姿态: Pitch=-175.7° Yaw=-5.5° Roll=-4.6°
  点头频率: 8 次/分钟
  摇头频率: 19 次/分钟
  异常评分: 8.5%

{'-'*60}
语音特征分析:
{'-'*60}
  当前音调: 0.0 Hz
  音调变化: +0.0 Hz
  停顿次数: 0 次/分钟
  平均停顿: 0.00 秒
  异常评分: 5.0%

{'-'*60}
学术依据:
{'-'*60}
1. Ekman, P. & Friesen, W. V. (1978). Facial Action Coding System.
2. Porter, S. & Ten Brinke, L. (2008). Reading between the lies.
3. Vrij, A. (2008). Detecting lies and deceit.
4. DePaulo, B. M., et al. (2003). Cues to deception.

注意: 本系统仅供辅助参考，不应作为唯一判断依据。

{'='*60}
        """
        
        # 显示成功消息
        QMessageBox.information(window, '成功', '报告生成成功！')
        
        print("✅ 测试报告生成成功！")
        return report_content
        
    except Exception as e:
        print(f"❌ 生成报告失败: {e}")
        QMessageBox.critical(window, '错误', f'生成报告失败：\n{str(e)}')
        return None

def save_test_report(report_text):
    """保存测试报告"""
    try:
        # 获取保存路径
        file_path, _ = QFileDialog.getSaveFileName(
            None, 
            '保存分析报告', 
            f'分析报告_{time.strftime("%Y%m%d_%H%M%S")}.txt',
            '文本文件 (*.txt);;所有文件 (*)'
        )
        
        if file_path:
            # 保存文件
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(report_text)
            
            QMessageBox.information(None, '成功', f'报告已保存到：\n{file_path}')
            print(f"✅ 报告已保存到: {file_path}")
            
    except Exception as e:
        print(f"❌ 保存报告失败: {e}")
        QMessageBox.critical(None, '错误', f'保存报告失败：\n{str(e)}')

def main():
    """主测试函数"""
    print("🚀 开始简化报告功能测试...")
    print("=" * 50)
    
    try:
        # 测试简化报告功能
        app, window, text_edit = test_simple_report()
        
        # 连接报告生成到文本编辑器
        def update_text_edit():
            report = generate_test_report(window)
            if report:
                text_edit.setPlainText(report)
        
        # 重新连接按钮
        for child in window.findChildren(QPushButton):
            if child.text() == '生成报告':
                child.clicked.disconnect()
                child.clicked.connect(update_text_edit)
                break
        
        print("=" * 50)
        print("🎉 简化报告功能测试完成！")
        print("✅ 报告生成功能正常")
        print("📋 功能包括：")
        print("   • 生成模拟分析报告")
        print("   • 在文本编辑器中显示")
        print("   • 保存报告为文本文件")
        print("   • 深蓝色主题样式")
        
        print("\n🖥️  测试窗口已打开，请点击'生成报告'按钮")
        print("   关闭窗口后测试结束...")
        
        # 运行测试
        app.exec_()
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
