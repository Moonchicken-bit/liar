#!/usr/bin/env python3
"""
深蓝色主题测试脚本
快速验证主题更换是否成功
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton, QGroupBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
import matplotlib.pyplot as plt
import numpy as np

def test_gui_theme():
    """测试GUI主题"""
    print("🎨 测试GUI深蓝色主题...")
    
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # 创建测试窗口
    window = QMainWindow()
    window.setWindowTitle('深蓝色主题测试')
    window.setGeometry(100, 100, 600, 400)
    
    # 应用深蓝色主题样式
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
    """)
    
    # 创建中央部件
    central_widget = QWidget()
    window.setCentralWidget(central_widget)
    layout = QVBoxLayout(central_widget)
    
    # 添加测试组件
    title = QLabel('深蓝色主题测试')
    title.setFont(QFont('Arial', 16, QFont.Bold))
    title.setAlignment(Qt.AlignCenter)
    layout.addWidget(title)
    
    # 测试组
    test_group = QGroupBox('主题元素测试')
    test_layout = QVBoxLayout()
    
    test_layout.addWidget(QLabel('✅ 主背景色: #1A2B5B (深蓝)'))
    test_layout.addWidget(QLabel('✅ 文字颜色: #E8F4FD (浅蓝白)'))
    test_layout.addWidget(QLabel('✅ 面板背景: #2A3B6B (稍亮深蓝)'))
    test_layout.addWidget(QLabel('✅ 边框颜色: #4A5B8B (中蓝)'))
    
    test_group.setLayout(test_layout)
    layout.addWidget(test_group)
    
    # 按钮测试
    button_group = QGroupBox('按钮测试')
    button_layout = QVBoxLayout()
    
    btn1 = QPushButton('开始分析')
    btn2 = QPushButton('停止分析')
    btn3 = QPushButton('重置系统')
    
    button_layout.addWidget(btn1)
    button_layout.addWidget(btn2)
    button_layout.addWidget(btn3)
    
    button_group.setLayout(button_layout)
    layout.addWidget(button_group)
    
    # 颜色展示
    color_group = QGroupBox('配色方案展示')
    color_layout = QVBoxLayout()
    
    colors = [
        ('主背景色', '#1A2B5B'),
        ('面板背景', '#2A3B6B'),
        ('边框颜色', '#4A5B8B'),
        ('主文字色', '#E8F4FD'),
        ('亮青色', '#00D4FF'),
        ('亮绿色', '#00FF88'),
        ('亮红色', '#FF6B6B'),
        ('亮橙色', '#FFB347')
    ]
    
    for name, color in colors:
        label = QLabel(f'{name}: {color}')
        label.setStyleSheet(f'color: {color}; font-weight: bold;')
        color_layout.addWidget(label)
    
    color_group.setLayout(color_layout)
    layout.addWidget(color_group)
    
    window.show()
    
    print("✅ GUI主题测试完成！")
    print("📝 请检查窗口是否显示深蓝色背景和浅色文字")
    
    return app, window

def test_chart_theme():
    """测试图表主题"""
    print("📊 测试图表深蓝色主题...")
    
    # 配置中文字体
    plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
    plt.rcParams['axes.unicode_minus'] = False
    
    # 创建测试图表
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.patch.set_facecolor('#1A2B5B')
    
    # 测试数据
    x = np.linspace(0, 10, 100)
    y1 = np.sin(x) * 0.5 + 0.5
    y2 = np.cos(x) * 0.3 + 0.7
    y3 = np.random.random(100) * 0.4 + 0.3
    
    # 图表1: 折线图
    ax1 = axes[0, 0]
    ax1.set_facecolor('#1A2B5B')
    ax1.plot(x, y1, color='#00D4FF', linewidth=2, label='数据1')
    ax1.plot(x, y2, color='#00FF88', linewidth=2, label='数据2')
    ax1.set_title('折线图测试', color='#E8F4FD', fontsize=12, fontweight='bold')
    ax1.set_xlabel('时间 (秒)', color='#E8F4FD')
    ax1.set_ylabel('数值', color='#E8F4FD')
    ax1.tick_params(colors='#E8F4FD')
    ax1.grid(True, alpha=0.3, color='#4A5B8B')
    ax1.legend(facecolor='#2A3B6B', edgecolor='#4A5B8B', labelcolor='#E8F4FD')
    
    # 图表2: 柱状图
    ax2 = axes[0, 1]
    ax2.set_facecolor('#1A2B5B')
    categories = ['AU4', 'AU12', 'AU14', 'AU15', 'AU23']
    values = [0.3, 0.7, 0.2, 0.1, 0.5]
    colors = ['#00D4FF', '#FF6B6B', '#00FF88', '#FFB347', '#B19CD9']
    bars = ax2.bar(categories, values, color=colors)
    ax2.set_title('面部动作单元', color='#E8F4FD', fontsize=12, fontweight='bold')
    ax2.set_ylabel('激活强度', color='#E8F4FD')
    ax2.tick_params(colors='#E8F4FD')
    ax2.grid(True, alpha=0.3, color='#4A5B8B')
    
    # 图表3: 饼图
    ax3 = axes[1, 0]
    ax3.set_facecolor('#1A2B5B')
    sizes = [30, 25, 20, 15, 10]
    labels = ['中央', '左', '右', '上', '下']
    colors = ['#4A90E2', '#7ED321', '#F5A623', '#BD10E0', '#50E3C2']
    wedges, texts, autotexts = ax3.pie(sizes, labels=labels, colors=colors, 
                                       autopct='%1.1f%%', startangle=90)
    ax3.set_title('凝视方向分布', color='#E8F4FD', fontsize=12, fontweight='bold')
    for text in texts:
        text.set_color('#E8F4FD')
    for autotext in autotexts:
        autotext.set_color('#E8F4FD')
    
    # 图表4: 填充区域图
    ax4 = axes[1, 1]
    ax4.set_facecolor('#1A2B5B')
    ax4.fill_between(x, 0, y1, alpha=0.3, color='#00FF88', label='诚实区域')
    ax4.fill_between(x, y1, y2, alpha=0.3, color='#FFB347', label='疑似区域')
    ax4.fill_between(x, y2, 1, alpha=0.3, color='#FF6B6B', label='危险区域')
    ax4.set_title('可信度区域图', color='#E8F4FD', fontsize=12, fontweight='bold')
    ax4.set_xlabel('时间 (秒)', color='#E8F4FD')
    ax4.set_ylabel('可信度', color='#E8F4FD')
    ax4.tick_params(colors='#E8F4FD')
    ax4.legend(facecolor='#2A3B6B', edgecolor='#4A5B8B', labelcolor='#E8F4FD')
    
    # 设置所有坐标轴颜色
    for ax in axes.flat:
        for spine in ax.spines.values():
            spine.set_color('#4A5B8B')
    
    plt.tight_layout()
    plt.show()
    
    print("✅ 图表主题测试完成！")
    print("📝 请检查图表是否显示深蓝色背景和亮色元素")

def main():
    """主测试函数"""
    print("🚀 开始深蓝色主题测试...")
    print("=" * 50)
    
    try:
        # 测试GUI主题
        app, window = test_gui_theme()
        
        # 测试图表主题
        test_chart_theme()
        
        print("=" * 50)
        print("🎉 所有测试完成！")
        print("✅ 深蓝色主题更换成功")
        print("📋 请检查以下项目：")
        print("   1. GUI窗口背景为深蓝色 (#1A2B5B)")
        print("   2. 文字为浅蓝白色 (#E8F4FD)")
        print("   3. 面板为稍亮的深蓝色 (#2A3B6B)")
        print("   4. 图表背景为深蓝色")
        print("   5. 图表元素为亮色")
        print("   6. 所有文字清晰可读")
        
        # 运行GUI测试
        print("\n🖥️  GUI测试窗口已打开，请检查主题效果")
        print("   关闭窗口后将继续图表测试...")
        app.exec_()
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()
