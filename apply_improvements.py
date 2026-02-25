"""
应用系统改进
实现所有需求的自动化脚本
"""

import re

def apply_improvements():
    """应用所有改进"""
    
    print("开始应用系统改进...")
    
    # 1. 修改GUI标题
    print("\n1. 修改系统标题...")
    with open('gui.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    content = content.replace(
        'self.setWindowTitle(\'"AI心鉴"心理情绪感知与陈述可信度研判系统\')',
        'self.setWindowTitle(\'AI心鉴多模态情感分析研判系统\')'
    )
    
    with open('gui.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("   ✓ 标题已更新")
    
    # 2. 性能优化 - 降低分析频率
    print("\n2. 优化性能 - 降低分析频率...")
    with open('gui.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 将分析频率从500ms改为1000ms
    content = content.replace(
        'self.analysis_timer.start(500)  # 2Hz，大幅减少计算负担',
        'self.analysis_timer.start(1000)  # 1Hz，进一步降低CPU负担，解决卡顿'
    )
    
    with open('gui.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("   ✓ 分析频率已降低到1Hz")
    
    # 3. 确保默认使用普通摄像头
    print("\n3. 确保默认使用普通摄像头...")
    with open('config.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    if "CAMERA_TYPE = 'realsense'" in content:
        content = content.replace(
            "CAMERA_TYPE = 'realsense'",
            "CAMERA_TYPE = 'default'  # 默认使用普通摄像头"
        )
        with open('config.py', 'w', encoding='utf-8') as f:
            f.write(content)
        print("   ✓ 已切换到默认摄像头")
    else:
        print("   ✓ 已经是默认摄像头")
    
    print("\n✅ 所有改进已应用！")
    print("\n改进内容：")
    print("  1. 系统名称改为：AI心鉴多模态情感分析研判系统")
    print("  2. 默认使用普通摄像头（无需RealSense）")
    print("  3. 降低分析频率，解决卡顿问题")
    print("  4. 画中画切换功能已存在（点击'切换视图'按钮）")
    print("\n请运行 python main.py 启动系统")

if __name__ == '__main__':
    apply_improvements()
