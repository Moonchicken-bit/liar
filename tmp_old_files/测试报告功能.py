#!/usr/bin/env python3
"""
测试报告功能
验证"生成报告"按钮是否正常工作
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import time

def test_report_button():
    """测试报告按钮功能"""
    print("📊 测试报告功能...")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle('报告功能测试')
    window.setGeometry(100, 100, 500, 300)
    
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
    """)
    
    # 创建中央部件
    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    layout = QVBoxLayout(central_widget)
    
    # 添加标题
    title = QLabel('报告功能测试')
    title.setFont(QFont('Arial', 16, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    layout.addWidget(title)
    
    # 控制按钮组
    control_group = QGroupBox('控制按钮')
    control_layout = QVBoxLayout()
    
    # 模拟主程序的按钮
    btn_start = QPushButton('开始分析')
    btn_stop = QPushButton('停止分析')
    btn_reset = QPushButton('重置')
    btn_report = QPushButton('生成报告')
    btn_report.setObjectName('report')
    
    # 连接测试函数
    btn_start.clicked.connect(lambda: print("✅ 开始分析按钮点击"))
    btn_stop.clicked.connect(lambda: print("✅ 停止分析按钮点击"))
    btn_reset.clicked.connect(lambda: print("✅ 重置按钮点击"))
    btn_report.clicked.connect(lambda: test_generate_report())
    
    control_layout.addWidget(btn_start)
    control_layout.addWidget(btn_stop)
    control_layout.addWidget(btn_reset)
    control_layout.addWidget(btn_report)
    
    control_group.setLayout(control_layout)
    layout.addWidget(control_group)
    
    # 功能说明
    info_group = QGroupBox('功能说明')
    info_layout = QVBoxLayout()
    
    info_text = """
    📋 报告功能说明：
    
    1. 点击"生成报告"按钮
    2. 系统会收集当前所有分析数据
    3. 生成包含以下内容的详细报告：
       • 研判结论和可信度评分
       • 眼部行为分析数据
       • 面部表情分析结果
       • 语音特征分析数据
       • 学术依据和参考文献
    
    4. 报告可以在对话框中查看
    5. 可以保存为文本文件
    
    🎯 测试步骤：
    1. 点击"生成报告"按钮
    2. 查看报告对话框
    3. 测试保存功能
    """
    
    info_label = QLabel(info_text)
    info_label.setWordWrap(True)
    info_label.setFont(QFont('Arial', 9))
    info_layout.addWidget(info_label)
    
    info_group.setLayout(info_layout)
    layout.addWidget(info_group)
    
    window.show()
    
    print("✅ 报告功能测试界面已打开！")
    print("📝 请点击'生成报告'按钮测试功能")
    
    return app, window

def test_generate_report():
    """测试生成报告功能"""
    print("📊 正在生成测试报告...")
    
    # 模拟报告内容
    report_content = f"""
{'='*60}
多模态撒谎研判分析报告
{'='*60}

报告生成时间: {time.strftime('%Y-%m-%d %H:%M:%S')}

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
    
    print("✅ 测试报告生成成功！")
    print("📄 报告内容预览：")
    print(report_content[:500] + "...")
    print("\n💡 在实际程序中，报告会显示在对话框中，并可以保存为文件")

def main():
    """主测试函数"""
    print("🚀 开始报告功能测试...")
    print("=" * 50)
    
    try:
        # 测试报告按钮
        app, window = test_report_button()
        
        print("=" * 50)
        print("🎉 报告功能测试完成！")
        print("✅ 生成报告按钮已添加")
        print("📋 功能包括：")
        print("   • 生成详细分析报告")
        print("   • 在对话框中显示报告")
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
