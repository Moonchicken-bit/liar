"""
GUI优化补丁
解决卡顿问题并实现新需求
"""

# 需要应用的修改：

# 1. 修改窗口标题
# 在 gui.py 第248行
# 原: self.setWindowTitle('"AI心鉴"心理情绪感知与陈述可信度研判系统')
# 改为: self.setWindowTitle('AI心鉴多模态情感分析研判系统')

# 2. 性能优化 - 降低分析频率
# 在 start_analysis 方法中
# 原: self.analysis_timer.start(500)  # 2Hz
# 改为: self.analysis_timer.start(1000)  # 1Hz，进一步降低CPU负担

# 3. 性能优化 - 跳帧处理
# 在 analyze_current_frame 方法开头添加：
# if self.frame_count % 2 != 0:  # 每2帧分析一次
#     return

# 4. 交换画中画位置（主显示和次要显示）
# 已实现 swap_pip_views 方法

# 5. 添加可折叠面板功能
# 需要创建新的可折叠GroupBox组件
