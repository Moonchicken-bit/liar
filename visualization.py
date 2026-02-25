"""
数据可视化模块
使用Matplotlib实时绘制分析图表
"""

import matplotlib
matplotlib.use('Qt5Agg')  # 使用Qt5后端

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
from collections import deque
from typing import List, Dict
import config

# 配置中文字体，解决中文显示为方格的问题
import platform
import matplotlib.font_manager as fm

def configure_chinese_font():
    """配置Matplotlib中文字体"""
    system = platform.system()
    
    if system == 'Windows':
        # Windows系统使用微软雅黑或黑体
        fonts = ['Microsoft YaHei', 'SimHei', 'KaiTi', 'FangSong']
    elif system == 'Darwin':  # macOS
        fonts = ['PingFang SC', 'Heiti SC', 'STHeiti', 'Arial Unicode MS']
    else:  # Linux
        fonts = ['WenQuanYi Micro Hei', 'WenQuanYi Zen Hei', 'Droid Sans Fallback', 'DejaVu Sans']
    
    # 尝试设置第一个可用的中文字体
    for font_name in fonts:
        try:
            # 检查字体是否存在
            available_fonts = [f.name for f in fm.fontManager.ttflist]
            if font_name in available_fonts:
                plt.rcParams['font.sans-serif'] = [font_name]
                plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题
                print(f"[字体配置] 成功设置中文字体: {font_name}")
                return
        except:
            continue
    
    # 如果都不可用，尝试使用系统默认字体
    print("[字体配置] 警告：未找到合适的中文字体，可能显示为方格")
    plt.rcParams['axes.unicode_minus'] = False

# 在模块加载时配置字体
configure_chinese_font()


class RealtimeChart(FigureCanvas):
    """
    实时折线图基类
    """
    
    def __init__(self, parent=None, title='', ylabel='', xlabel='时间(秒)', 
                 ylim=(0, 1), buffer_size=config.BUFFER_SIZE, color='#00D4FF'):
        """
        初始化实时图表
        
        Args:
            parent: 父窗口
            title: 图表标题
            ylabel: Y轴标签
            xlabel: X轴标签
            ylim: Y轴范围
            buffer_size: 数据缓冲区大小
            color: 线条颜色（默认亮蓝色）
        """
        # 创建Figure - 深蓝色主题（增大尺寸）
        self.fig = Figure(figsize=(7, 3.5), dpi=80, facecolor='#1A2B5B')
        self.ax = self.fig.add_subplot(111)
        
        # 初始化父类
        super().__init__(self.fig)
        self.setParent(parent)
        
        # 图表设置 - 深蓝色主题
        self.ax.set_facecolor('#1A2B5B')
        self.ax.set_title(title, fontsize=10, fontweight='bold', color='#E8F4FD')
        self.ax.set_xlabel(xlabel, fontsize=9, color='#E8F4FD')
        self.ax.set_ylabel(ylabel, fontsize=9, color='#E8F4FD')
        self.ax.set_ylim(ylim)
        self.ax.grid(True, alpha=0.3, color='#4A5B8B')
        
        # 设置坐标轴颜色
        self.ax.tick_params(colors='#E8F4FD', labelsize=8)
        self.ax.spines['bottom'].set_color('#4A5B8B')
        self.ax.spines['top'].set_color('#4A5B8B')
        self.ax.spines['right'].set_color('#4A5B8B')
        self.ax.spines['left'].set_color('#4A5B8B')
        
        # 数据缓冲区
        self.data_buffer = deque(maxlen=buffer_size)
        self.time_buffer = deque(maxlen=buffer_size)
        
        # 绘图线条 - 使用亮色以适应深色背景
        self.line, = self.ax.plot([], [], color=color, linewidth=2)
        
        # 调整布局
        self.fig.tight_layout()
        
    def update_data(self, new_value: float, timestamp: float):
        """
        更新数据
        
        Args:
            new_value: 新数据值
            timestamp: 时间戳
        """
        self.data_buffer.append(new_value)
        self.time_buffer.append(timestamp)
        
    def refresh_plot(self):
        """刷新图表"""
        if len(self.data_buffer) > 0 and len(self.time_buffer) > 0:
            # 转换为相对时间（秒）
            times = list(self.time_buffer)
            values = list(self.data_buffer)
            
            if len(times) > 0:
                start_time = times[0]
                relative_times = [t - start_time for t in times]
                
                # 更新线条数据
                self.line.set_data(relative_times, values)
                
                # 调整X轴范围
                if len(relative_times) > 0:
                    self.ax.set_xlim(0, max(10, max(relative_times)))
                
                # 重绘
                self.draw()


class BlinkRateChart(RealtimeChart):
    """
    眨眼频率实时图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='眨眼频率 (次/分钟)',
            ylabel='眨眼频率',
            xlabel='时间 (秒)',
            ylim=(0, 40)
        )
        
        # 添加正常范围参考线 - 深色主题
        self.ax.axhline(y=config.EYE_BLINK_THRESHOLD['normal_min'], 
                       color='#00FF88', linestyle='--', alpha=0.7, label='正常下限')
        self.ax.axhline(y=config.EYE_BLINK_THRESHOLD['normal_max'], 
                       color='#00FF88', linestyle='--', alpha=0.7, label='正常上限')
        self.ax.axhline(y=config.EYE_BLINK_THRESHOLD['suspicious_low'], 
                       color='#FF6B6B', linestyle=':', alpha=0.5, label='异常下限')
        self.ax.axhline(y=config.EYE_BLINK_THRESHOLD['suspicious_high'], 
                       color='#FF6B6B', linestyle=':', alpha=0.5, label='异常上限')
        self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')


class MouthExpressionChart(RealtimeChart):
    """
    嘴部微表情强度实时图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='嘴部微表情强度',
            ylabel='强度值',
            xlabel='时间 (秒)',
            ylim=(0, 1.5)
        )
        
        # 添加阈值参考线 - 深色主题
        self.ax.axhline(y=0.5, color='#FFB347', linestyle='--', 
                       alpha=0.7, label='显著阈值')
        self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')


class CredibilityChart(RealtimeChart):
    """
    可信度评分实时图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='实时可信度评分',
            ylabel='可信度',
            xlabel='时间 (秒)',
            ylim=(0, 1.05)
        )
        
        # 修改线条颜色为亮绿色 - 深色主题
        self.line.set_color('#00FF88')
        self.line.set_linewidth(2.5)
        
        # 添加阈值参考线 - 深色主题
        self.ax.axhline(y=config.CREDIBILITY_THRESHOLDS['honest'], 
                       color='#00FF88', linestyle='--', alpha=0.7, label='诚实阈值')
        self.ax.axhline(y=config.CREDIBILITY_THRESHOLDS['suspicious'], 
                       color='#FFB347', linestyle='--', alpha=0.7, label='疑似阈值')
        self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')
        
        # 填充背景颜色区域 - 深色主题
        self.ax.axhspan(config.CREDIBILITY_THRESHOLDS['honest'], 1.0, 
                       alpha=0.15, color='#00FF88')
        self.ax.axhspan(config.CREDIBILITY_THRESHOLDS['suspicious'], 
                       config.CREDIBILITY_THRESHOLDS['honest'], 
                       alpha=0.15, color='#FFB347')
        self.ax.axhspan(0, config.CREDIBILITY_THRESHOLDS['suspicious'], 
                       alpha=0.15, color='#FF6B6B')


class MultiLineChart(FigureCanvas):
    """
    多条线的实时图表
    用于显示多个相关指标
    """
    
    def __init__(self, parent=None, title='', ylabel='', xlabel='时间(秒)',
                 ylim=(0, 1), line_labels=None):
        """
        初始化多线图表
        
        Args:
            parent: 父窗口
            title: 图表标题
            ylabel: Y轴标签
            xlabel: X轴标签
            ylim: Y轴范围
            line_labels: 线条标签列表
        """
        # 创建Figure - 深蓝色主题（增大尺寸）
        self.fig = Figure(figsize=(7, 3.5), dpi=80, facecolor='#1A2B5B')
        self.ax = self.fig.add_subplot(111)
        
        # 初始化父类
        super().__init__(self.fig)
        self.setParent(parent)
        
        # 图表设置 - 深蓝色主题
        self.ax.set_facecolor('#1A2B5B')
        self.ax.set_title(title, fontsize=10, fontweight='bold', color='#E8F4FD')
        self.ax.set_xlabel(xlabel, fontsize=9, color='#E8F4FD')
        self.ax.set_ylabel(ylabel, fontsize=9, color='#E8F4FD')
        self.ax.set_ylim(ylim)
        self.ax.grid(True, alpha=0.3, color='#4A5B8B')
        
        # 设置坐标轴颜色
        self.ax.tick_params(colors='#E8F4FD', labelsize=8)
        self.ax.spines['bottom'].set_color('#4A5B8B')
        self.ax.spines['top'].set_color('#4A5B8B')
        self.ax.spines['right'].set_color('#4A5B8B')
        self.ax.spines['left'].set_color('#4A5B8B')
        
        # 线条标签
        self.line_labels = line_labels or []
        
        # 数据缓冲区（字典，每条线一个）
        self.data_buffers = {}
        self.time_buffer = deque(maxlen=config.BUFFER_SIZE)
        
        # 绘图线条 - 深色主题配色
        self.lines = {}
        colors = ['#00D4FF', '#FF6B6B', '#00FF88', '#FFB347', '#B19CD9', '#FFA07A']
        
        for i, label in enumerate(self.line_labels):
            color = colors[i % len(colors)]
            line, = self.ax.plot([], [], color=color, linewidth=2, label=label)
            self.lines[label] = line
            self.data_buffers[label] = deque(maxlen=config.BUFFER_SIZE)
        
        if len(self.line_labels) > 0:
            self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                          edgecolor='#4A5B8B', labelcolor='#E8F4FD')
        
        # 调整布局
        self.fig.tight_layout()
    
    def update_data(self, label: str, new_value: float, timestamp: float):
        """
        更新指定线条的数据
        
        Args:
            label: 线条标签
            new_value: 新数据值
            timestamp: 时间戳
        """
        if label in self.data_buffers:
            self.data_buffers[label].append(new_value)
            
            # 更新时间缓冲区（共享）
            if len(self.time_buffer) == 0 or self.time_buffer[-1] != timestamp:
                self.time_buffer.append(timestamp)
    
    def refresh_plot(self):
        """刷新图表"""
        if len(self.time_buffer) > 0:
            times = list(self.time_buffer)
            start_time = times[0]
            relative_times = [t - start_time for t in times]
            
            # 更新所有线条
            for label, line in self.lines.items():
                values = list(self.data_buffers[label])
                
                # 确保数据长度匹配
                if len(values) == len(relative_times):
                    line.set_data(relative_times, values)
            
            # 调整X轴范围
            if len(relative_times) > 0:
                self.ax.set_xlim(0, max(10, max(relative_times)))
            
            # 重绘
            self.draw()


class ActionUnitsChart(MultiLineChart):
    """
    面部动作单元(AU)图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='面部动作单元 (AU) 激活强度',
            ylabel='激活强度',
            xlabel='时间 (秒)',
            ylim=(0, 1.2),
            line_labels=['AU4', 'AU12', 'AU14', 'AU15', 'AU23']
        )
    
    def update_data(self, au_data: dict, timestamp: float):
        """
        更新AU数据
        
        Args:
            au_data: AU数据字典，包含 {'AU4': float, 'AU12': float, ...}
            timestamp: 时间戳
        """
        for au_name, value in au_data.items():
            if au_name in self.data_buffers:
                self.data_buffers[au_name].append(value)
        
        # 更新时间缓冲区（共享）
        if len(self.time_buffer) == 0 or self.time_buffer[-1] != timestamp:
            self.time_buffer.append(timestamp)


class ModalityScoresChart(MultiLineChart):
    """
    各模态评分图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='各模态正常性评分',
            ylabel='评分 (1=正常, 0=异常)',
            xlabel='时间 (秒)',
            ylim=(0, 1.05),
            line_labels=['眼部', '面部', '语音']
        )
        
        # 添加参考线 - 深色主题
        self.ax.axhline(y=0.7, color='#00FF88', linestyle='--', 
                       alpha=0.5, label='良好阈值')
        self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')


class PitchChart(RealtimeChart):
    """
    语音基频图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='语音基频 (Hz)',
            ylabel='频率 (Hz)',
            xlabel='时间 (秒)',
            ylim=(0, 400)
        )
        
        # 添加正常范围参考线 - 深色主题
        self.ax.axhline(y=120, color='#00FF88', linestyle='--', 
                      alpha=0.5, label='基线')
        self.ax.axhline(y=180, color='#FF6B6B', linestyle=':', 
                      alpha=0.5, label='压力阈值')
        self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')


class AudioEnergyChart(RealtimeChart):
    """
    语音能量图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='语音能量',
            ylabel='能量值',
            xlabel='时间 (秒)',
            ylim=(0, 0.5)
        )
        
        # 添加说话阈值参考线
        self.ax.axhline(y=0.01, color='#FFB347', linestyle='--', 
                      alpha=0.7, label='说话阈值')
        self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')


class PauseAnalysisChart(RealtimeChart):
    """
    停顿分析图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='语音停顿频率 (次/分钟)',
            ylabel='停顿频率',
            xlabel='时间 (秒)',
            ylim=(0, 15)
        )
        
        # 添加正常范围参考线
        self.ax.axhline(y=5, color='#00FF88', linestyle='--', 
                      alpha=0.7, label='正常上限')
        self.ax.axhline(y=8, color='#FFB347', linestyle='--', 
                      alpha=0.7, label='可疑阈值')
        self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')


class AudioAbnormalityChart(RealtimeChart):
    """
    语音异常评分图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='语音异常评分',
            ylabel='异常度',
            xlabel='时间 (秒)',
            ylim=(0, 1.05)
        )
        
        # 修改线条颜色为橙色
        self.line.set_color('#FFB347')
        self.line.set_linewidth(2.5)
        
        # 添加阈值参考线
        self.ax.axhline(y=0.3, color='#00FF88', linestyle='--', 
                      alpha=0.7, label='正常阈值')
        self.ax.axhline(y=0.5, color='#FFB347', linestyle='--', 
                      alpha=0.7, label='可疑阈值')
        self.ax.axhline(y=0.7, color='#FF6B6B', linestyle='--', 
                      alpha=0.7, label='异常阈值')
        self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')
        
        # 填充背景颜色区域
        self.ax.axhspan(0, 0.3, alpha=0.15, color='#00FF88')
        self.ax.axhspan(0.3, 0.5, alpha=0.15, color='#FFB347')
        self.ax.axhspan(0.5, 1.05, alpha=0.15, color='#FF6B6B')


class BodyPoseAbnormalityChart(RealtimeChart):
    """
    肢体姿态异常评分图表
    """
    
    def __init__(self, parent=None):
        super().__init__(
            parent=parent,
            title='肢体异常评分',
            ylabel='异常度',
            xlabel='时间 (秒)',
            ylim=(0, 1.05)
        )
        
        # 修改线条颜色为紫色
        self.line.set_color('#9370DB')
        self.line.set_linewidth(2.5)
        
        # 添加阈值参考线
        self.ax.axhline(y=0.3, color='#00FF88', linestyle='--', 
                      alpha=0.7, label='正常阈值')
        self.ax.axhline(y=0.5, color='#FFB347', linestyle='--', 
                      alpha=0.7, label='可疑阈值')
        self.ax.axhline(y=0.7, color='#FF6B6B', linestyle='--', 
                      alpha=0.7, label='异常阈值')
        self.ax.legend(fontsize=7, loc='upper right', facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')
        
        # 填充背景颜色区域
        self.ax.axhspan(0, 0.3, alpha=0.15, color='#00FF88')
        self.ax.axhspan(0.3, 0.5, alpha=0.15, color='#FFB347')
        self.ax.axhspan(0.5, 1.05, alpha=0.15, color='#FF6B6B')


class BodyLanguageMultiChart(FigureCanvas):
    """
    肢体语言多通道图表
    同时显示4个相关指标的波形
    """
    
    def __init__(self, parent=None):
        """初始化多通道肢体语言图表"""
        # 创建Figure - 深蓝色主题（增大尺寸）
        self.fig = Figure(figsize=(7, 6.5), dpi=80, facecolor='#1A2B5B')
        
        # 初始化父类
        super().__init__(self.fig)
        self.setParent(parent)
        
        # 创建4个子图
        self.axes = []
        titles = ['姿势变化', '手臂活动', '触摸面部', '肢体紧张']
        colors = ['#4CAF50', '#FF6B6B', '#FFB347', '#9370DB']
        ylabels = ['变化幅度', '活动强度', '接触程度', '紧张度']
        
        for i, (title, color, ylabel) in enumerate(zip(titles, colors, ylabels)):
            ax = self.fig.add_subplot(4, 1, i+1)
            
            # 图表设置 - 深蓝色主题
            ax.set_facecolor('#1A2B5B')
            ax.set_title(title, fontsize=9, fontweight='bold', color='#E8F4FD')
            
            # 最后一个子图显示x轴标签
            if i == 3:
                ax.set_xlabel('时间 (秒)', fontsize=8, color='#E8F4FD')
            else:
                ax.set_xticklabels([])
            
            ax.set_ylabel(ylabel, fontsize=8, color='#E8F4FD')
            ax.set_ylim(0, 1.05)
            ax.grid(True, alpha=0.3, color='#4A5B8B')
            
            # 设置坐标轴颜色
            ax.tick_params(colors='#E8F4FD', labelsize=7)
            ax.spines['bottom'].set_color('#4A5B8B')
            ax.spines['top'].set_color('#4A5B8B')
            ax.spines['right'].set_color('#4A5B8B')
            ax.spines['left'].set_color('#4A5B8B')
            
            # 创建线条
            line, = ax.plot([], [], color=color, linewidth=2)
            
            self.axes.append({
                'ax': ax, 
                'line': line,
                'title': title
            })
        
        # 数据缓冲区
        self.buffer_size = config.BUFFER_SIZE
        self.data_buffers = {
            'posture': deque(maxlen=self.buffer_size),
            'arms': deque(maxlen=self.buffer_size),
            'face_touch': deque(maxlen=self.buffer_size),
            'tension': deque(maxlen=self.buffer_size)
        }
        self.time_buffer = deque(maxlen=self.buffer_size)
        
        # 调整布局
        self.fig.tight_layout()
        self.fig.subplots_adjust(hspace=0.4)
    
    def update_data(self, channel_name: str, new_value: float, timestamp: float):
        """
        更新指定通道的数据
        
        Args:
            channel_name: 通道名称 ('posture', 'arms', 'face_touch', 'tension')
            new_value: 新数据值
            timestamp: 时间戳
        """
        if channel_name in self.data_buffers:
            self.data_buffers[channel_name].append(new_value)
            
            # 更新时间缓冲区（共享）
            if len(self.time_buffer) == 0 or self.time_buffer[-1] != timestamp:
                self.time_buffer.append(timestamp)
    
    def update_all_channels(self, channel_data: dict, timestamp: float):
        """
        一次性更新所有通道的数据
        
        Args:
            channel_data: 包含所有通道数据的字典
            timestamp: 时间戳
        """
        for channel_name, value in channel_data.items():
            self.update_data(channel_name, value, timestamp)
    
    def refresh_plot(self):
        """刷新图表"""
        if len(self.time_buffer) == 0:
            return
            
        times = list(self.time_buffer)
        start_time = times[0]
        relative_times = [t - start_time for t in times]
        
        # 更新所有通道
        channels = ['posture', 'arms', 'face_touch', 'tension']
        
        for i, channel in enumerate(channels):
            values = list(self.data_buffers[channel])
            
            # 确保数据长度匹配
            if len(values) == len(relative_times):
                self.axes[i]['line'].set_data(relative_times, values)
                
                # 调整X轴范围
                self.axes[i]['ax'].set_xlim(0, max(10, max(relative_times)))
        
        # 重绘
        self.draw()


class GazeDirectionPlot(FigureCanvas):
    """
    凝视方向统计图（饼图或柱状图）
    """
    
    def __init__(self, parent=None):
        """初始化凝视方向图表"""
        # 创建Figure - 深蓝色主题
        self.fig = Figure(figsize=(4, 3), dpi=80, facecolor='#1A2B5B')
        self.ax = self.fig.add_subplot(111)
        
        # 初始化父类
        super().__init__(self.fig)
        self.setParent(parent)
        
        # 图表设置 - 深蓝色主题
        self.ax.set_facecolor('#1A2B5B')
        self.ax.set_title('凝视方向分布', fontsize=10, fontweight='bold', color='#E8F4FD')
        
        # 方向标签（包含所有9个方向）
        self.directions = ['center', 'left', 'right', 'up', 'down', 
                          'left_up', 'right_up', 'left_down', 'right_down']
        self.direction_counts = {d: 0 for d in self.directions}
        
        # 中文标签映射
        self.direction_labels_cn = {
            'center': '中央',
            'left': '左',
            'right': '右',
            'up': '上',
            'down': '下',
            'left_up': '左上',
            'right_up': '右上',
            'left_down': '左下',
            'right_down': '右下'
        }
        
        # 调整布局
        self.fig.tight_layout()
    
    def update_data(self, direction: str):
        """
        更新凝视方向数据
        
        Args:
            direction: 凝视方向
        """
        if direction in self.direction_counts:
            self.direction_counts[direction] += 1
    
    def refresh_plot(self):
        """刷新图表"""
        self.ax.clear()
        
        # 获取非零的方向 - 深色主题配色
        labels = []
        sizes = []
        colors = []
        color_map = {
            'center': '#4A90E2',      # 亮蓝色
            'left': '#7ED321',        # 亮绿色
            'right': '#F5A623',       # 亮橙色
            'up': '#BD10E0',          # 亮紫色
            'down': '#50E3C2',        # 亮青色
            'left_up': '#B8E986',     # 浅绿色
            'right_up': '#F8E71C',    # 亮黄色
            'left_down': '#D0021B',   # 亮红色
            'right_down': '#9013FE'   # 深紫色
        }
        
        for direction, count in self.direction_counts.items():
            if count > 0:
                # 使用中文标签
                label_cn = self.direction_labels_cn.get(direction, direction)
                labels.append(label_cn)
                sizes.append(count)
                colors.append(color_map.get(direction, 'gray'))
        
        if len(sizes) > 0:
            # 绘制饼图 - 深色主题
            self.ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
                       startangle=90, textprops={'fontsize': 8, 'color': '#E8F4FD'})
            self.ax.axis('equal')
        else:
            self.ax.text(0.5, 0.5, '暂无数据', ha='center', va='center',
                        transform=self.ax.transAxes, fontsize=12, color='#E8F4FD')
        
        self.ax.set_title('凝视方向分布', fontsize=10, fontweight='bold', color='#E8F4FD')
        self.draw()
    
    def reset(self):
        """重置统计数据"""
        self.direction_counts = {d: 0 for d in self.directions}


class HeartRateChart(RealtimeChart):
    """心率实时图表"""
    
    def __init__(self):
        super().__init__(
            title='心率监测 (BPM)',
            ylabel='心率 (次/分钟)',
            color='#E74C3C',  # 红色
            ylim=(40, 140)
        )
        # 添加正常心率范围参考线
        self.ax.axhline(y=60, color='#4A5B8B', linestyle='--', linewidth=1, alpha=0.5)
        self.ax.axhline(y=100, color='#4A5B8B', linestyle='--', linewidth=1, alpha=0.5)
        self.ax.text(0.02, 0.15, '正常范围: 60-100 BPM', transform=self.ax.transAxes,
                    fontsize=7, color='#E8F4FD', alpha=0.7)


class HRVChart(RealtimeChart):
    """心率变异性(HRV)图表"""
    
    def __init__(self):
        super().__init__(
            title='心率变异性 (HRV)',
            ylabel='HRV',
            color='#9B59B6',  # 紫色
            ylim=(0, 20)
        )


class RGBSignalChart(FigureCanvas):
    """
    RGB信号实时图表 - 显示rPPG检测的三通道原始信号
    """
    
    def __init__(self, parent=None):
        """初始化RGB信号图表"""
        # 创建Figure和Axes
        self.fig = Figure(figsize=(6, 3), facecolor='#1A2B5B')
        self.ax = self.fig.add_subplot(111)
        
        # 初始化Canvas
        super().__init__(self.fig)
        self.setParent(parent)
        
        # 设置图表样式
        self.ax.set_facecolor('#2A3B6B')
        self.ax.set_title('RGB信号波形 (rPPG)', color='#E8F4FD', fontsize=10, fontweight='bold')
        self.ax.set_xlabel('时间 (帧)', color='#E8F4FD', fontsize=8)
        self.ax.set_ylabel('归一化强度', color='#E8F4FD', fontsize=8)
        self.ax.tick_params(colors='#E8F4FD', labelsize=7)
        self.ax.grid(True, alpha=0.2, color='#E8F4FD', linestyle='--', linewidth=0.5)
        self.ax.set_ylim(-0.5, 0.5)
        
        # 设置spine颜色
        for spine in self.ax.spines.values():
            spine.set_edgecolor('#4A5B8B')
            spine.set_linewidth(1.5)
        
        # 初始化三条线（RGB三个通道）
        self.line_red, = self.ax.plot([], [], 'r-', linewidth=1.5, label='Red', alpha=0.8)
        self.line_green, = self.ax.plot([], [], 'g-', linewidth=1.5, label='Green', alpha=0.8)
        self.line_blue, = self.ax.plot([], [], 'b-', linewidth=1.5, label='Blue', alpha=0.8)
        
        # 添加图例
        self.ax.legend(loc='upper right', fontsize=7, framealpha=0.8, facecolor='#2A3B6B', 
                      edgecolor='#4A5B8B', labelcolor='#E8F4FD')
        
        # 调整布局
        self.fig.tight_layout()
        
        print("[RGB信号图表] 初始化完成")
    
    def update_data(self, red_data, green_data, blue_data):
        """
        更新RGB信号数据
        
        Args:
            red_data: 红色通道数据列表
            green_data: 绿色通道数据列表
            blue_data: 蓝色通道数据列表
        """
        try:
            if len(red_data) == 0 or len(green_data) == 0 or len(blue_data) == 0:
                return
            
            # 转换为numpy数组
            red_array = np.array(list(red_data))
            green_array = np.array(list(green_data))
            blue_array = np.array(list(blue_data))
            
            # 归一化到[-0.5, 0.5]范围
            def normalize_signal(signal):
                if len(signal) > 1:
                    mean_val = np.mean(signal)
                    std_val = np.std(signal)
                    if std_val > 0:
                        normalized = (signal - mean_val) / (std_val * 4)  # 除以4使信号更易读
                        return np.clip(normalized, -0.5, 0.5)
                return signal - np.mean(signal)
            
            red_norm = normalize_signal(red_array)
            green_norm = normalize_signal(green_array)
            blue_norm = normalize_signal(blue_array)
            
            # x轴为帧索引
            x_data = np.arange(len(red_norm))
            
            # 更新线条数据
            self.line_red.set_data(x_data, red_norm)
            self.line_green.set_data(x_data, green_norm)
            self.line_blue.set_data(x_data, blue_norm)
            
            # 调整x轴范围
            if len(x_data) > 0:
                self.ax.set_xlim(0, max(len(x_data), 128))
            
        except Exception as e:
            print(f"[RGB信号图表] 更新数据错误: {e}")
    
    def refresh_plot(self):
        """刷新图表显示"""
        try:
            self.draw()
        except Exception as e:
            print(f"[RGB信号图表] 刷新错误: {e}")


class HealthRiskGaugeChart(FigureCanvas):
    """
    健康风险仪表盘图表
    显示抑郁症和猝死风险的仪表盘
    """
    
    def __init__(self, parent=None, width=5, height=3, dpi=100):
        """初始化健康风险仪表盘图表"""
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='white')
        super().__init__(self.fig)
        self.setParent(parent)
        
        # 创建两个子图（上下布局）
        self.ax1 = self.fig.add_subplot(211)  # 抑郁症风险
        self.ax2 = self.fig.add_subplot(212)  # 猝死风险
        
        self.fig.tight_layout(pad=2.0)
        
        # 初始化数据
        self.depression_risk = 0.0
        self.sudden_death_risk = 0.0
        
        # 初始化图表
        self._init_plot()
    
    def _init_plot(self):
        """初始化图表"""
        # 设置深蓝色背景，与系统主题一致
        self.fig.patch.set_facecolor('#1A2332')
        
        # 抑郁症风险仪表盘
        self.ax1.set_title('抑郁症风险', fontsize=10, fontweight='bold', color='white')
        self.ax1.set_xlim(0, 100)
        self.ax1.set_ylim(0, 1)
        self.ax1.set_facecolor('#1A2332')
        self.ax1.axis('off')
        
        # 猝死风险仪表盘
        self.ax2.set_title('心血管健康风险', fontsize=10, fontweight='bold', color='white')
        self.ax2.set_xlim(0, 100)
        self.ax2.set_ylim(0, 1)
        self.ax2.set_facecolor('#1A2332')
        self.ax2.axis('off')
        
        self.draw()
    
    def update_data(self, depression_risk: float, sudden_death_risk: float):
        """更新风险数据"""
        try:
            self.depression_risk = depression_risk
            self.sudden_death_risk = sudden_death_risk
            
            # 清空并重绘
            self.ax1.clear()
            self.ax2.clear()
            
            # 绘制抑郁症风险
            self._draw_gauge(self.ax1, depression_risk, '抑郁症风险')
            
            # 绘制猝死风险
            self._draw_gauge(self.ax2, sudden_death_risk, '心血管健康风险')
            
            self.fig.tight_layout(pad=2.0)
            self.draw()
            
        except Exception as e:
            print(f"[健康风险仪表盘] 更新数据错误: {e}")
    
    def _draw_gauge(self, ax, risk_value, title):
        """绘制单个仪表盘"""
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 1)
        ax.set_facecolor('#1A2332')  # 深蓝色背景
        ax.axis('off')
        ax.set_title(title, fontsize=10, fontweight='bold', color='white')
        
        # 确定颜色 - 使用更柔和的配色
        if risk_value >= 70:
            color = '#FF6B6B'  # 柔和红色 - 高风险
            level = '高风险'
        elif risk_value >= 40:
            color = '#FFB84D'  # 柔和橙色 - 中风险
            level = '中风险'
        elif risk_value >= 20:
            color = '#FFA726'  # 淡橙色 - 低风险
            level = '低风险'
        else:
            color = '#4ECDC4'  # 青色 - 正常
            level = '正常'
        
        # 绘制背景条（深色）
        ax.barh(0.5, 100, height=0.3, color='#2C3E50', alpha=0.5)
        
        # 绘制风险条
        ax.barh(0.5, risk_value, height=0.3, color=color, alpha=0.9)
        
        # 添加文字（白色）
        ax.text(50, 0.8, f'{risk_value:.1f}%', ha='center', va='center', 
                fontsize=14, fontweight='bold', color='white')
        ax.text(50, 0.2, level, ha='center', va='center', 
                fontsize=10, color=color)


class HealthRiskTrendChart(FigureCanvas):
    """
    健康风险趋势图表
    显示风险随时间的变化
    """
    
    def __init__(self, parent=None, width=5, height=3, dpi=100):
        """初始化健康风险趋势图表"""
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#1A2332')  # 深蓝色背景
        super().__init__(self.fig)
        self.setParent(parent)
        
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#1A2332')  # 深蓝色背景
        self.fig.tight_layout(pad=2.0)
        
        # 数据队列
        self.max_points = 60  # 显示最近60个点
        self.depression_data = deque(maxlen=self.max_points)
        self.sudden_death_data = deque(maxlen=self.max_points)
        
        # 初始化线条 - 使用明亮的颜色在深色背景上显示
        self.line_depression, = self.ax.plot([], [], color='#FF6B6B', linewidth=2, 
                                            label='抑郁症风险', alpha=0.9)
        self.line_sudden_death, = self.ax.plot([], [], color='#FFB84D', linewidth=2, 
                                              label='心血管风险', alpha=0.9)
        
        # 设置图表 - 白色文字
        self.ax.set_title('健康风险趋势', fontsize=10, fontweight='bold', color='white')
        self.ax.set_xlabel('时间', fontsize=9, color='white')
        self.ax.set_ylabel('风险概率 (%)', fontsize=9, color='white')
        self.ax.set_xlim(0, self.max_points)
        self.ax.set_ylim(0, 100)
        self.ax.grid(True, alpha=0.2, linestyle='--', color='white')
        self.ax.tick_params(colors='white', labelsize=8)
        self.ax.legend(loc='upper right', fontsize=8, facecolor='#2C3E50', 
                      edgecolor='white', labelcolor='white')
        
        # 添加风险区域标识 - 使用更柔和的颜色
        self.ax.axhspan(70, 100, alpha=0.15, color='#FF6B6B')
        self.ax.axhspan(40, 70, alpha=0.15, color='#FFB84D')
        self.ax.axhspan(0, 40, alpha=0.15, color='#4ECDC4')
        
        self.draw()
    
    def update_data(self, depression_risk: float, sudden_death_risk: float):
        """更新数据"""
        try:
            self.depression_data.append(depression_risk)
            self.sudden_death_data.append(sudden_death_risk)
            
            # 更新线条数据
            x_data = np.arange(len(self.depression_data))
            self.line_depression.set_data(x_data, list(self.depression_data))
            self.line_sudden_death.set_data(x_data, list(self.sudden_death_data))
            
            # 调整x轴范围
            if len(self.depression_data) > 0:
                self.ax.set_xlim(max(0, len(self.depression_data) - self.max_points), 
                               max(self.max_points, len(self.depression_data)))
            
            self.draw()
            
        except Exception as e:
            print(f"[健康风险趋势] 更新数据错误: {e}")
    
    def clear_data(self):
        """清空数据"""
        self.depression_data.clear()
        self.sudden_death_data.clear()
        self.line_depression.set_data([], [])
        self.line_sudden_death.set_data([], [])
        self.draw()


class HealthIndicatorsChart(FigureCanvas):
    """
    健康指标雷达图
    显示各项健康相关指标
    """
    
    def __init__(self, parent=None, width=5, height=3, dpi=100):
        """初始化健康指标雷达图"""
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#1A2332')  # 深蓝色背景
        super().__init__(self.fig)
        self.setParent(parent)
        
        self.ax = self.fig.add_subplot(111, projection='polar')
        self.ax.set_facecolor('#1A2332')  # 深蓝色背景
        self.fig.tight_layout(pad=2.0)
        
        # 指标名称
        self.indicators = ['眨眼频率', '凝视稳定', '面部表情', 
                          '语音特征', '肢体活动', '心率稳定']
        self.num_indicators = len(self.indicators)
        
        # 角度
        self.angles = np.linspace(0, 2 * np.pi, self.num_indicators, endpoint=False).tolist()
        self.angles += self.angles[:1]  # 闭合
        
        # 初始化数据
        self.values = [0] * self.num_indicators
        
        # 初始化图表
        self._init_plot()
    
    def _init_plot(self):
        """初始化图表"""
        self.ax.clear()
        self.ax.set_facecolor('#1A2332')  # 深蓝色背景
        self.ax.set_title('健康指标评估', fontsize=10, fontweight='bold', pad=20, color='white')
        
        # 设置刻度 - 白色
        self.ax.set_ylim(0, 100)
        self.ax.set_yticks([20, 40, 60, 80, 100])
        self.ax.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=8, color='white')
        
        # 设置标签 - 白色
        self.ax.set_xticks(self.angles[:-1])
        self.ax.set_xticklabels(self.indicators, fontsize=9, color='white')
        
        # 网格线 - 白色
        self.ax.grid(True, color='white', alpha=0.2, linestyle='--')
        
        self.draw()
    
    def update_data(self, blink_score, gaze_score, facial_score, 
                   audio_score, body_score, heart_score):
        """更新数据"""
        try:
            self.values = [blink_score, gaze_score, facial_score, 
                          audio_score, body_score, heart_score]
            
            # 清空并重绘
            self.ax.clear()
            self.ax.set_facecolor('#1A2332')  # 深蓝色背景
            self.ax.set_title('健康指标评估', fontsize=10, fontweight='bold', pad=20, color='white')
            
            # 闭合数据
            values_closed = self.values + [self.values[0]]
            
            # 绘制数据 - 使用青色系
            self.ax.plot(self.angles, values_closed, 'o-', linewidth=2.5, 
                        color='#4ECDC4', label='当前状态', markersize=6)
            self.ax.fill(self.angles, values_closed, alpha=0.3, color='#4ECDC4')
            
            # 添加参考线（正常值）- 白色虚线
            normal_values = [70] * (self.num_indicators + 1)
            self.ax.plot(self.angles, normal_values, '--', linewidth=1.5, 
                        color='white', alpha=0.5, label='正常阈值')
            
            # 设置刻度 - 白色
            self.ax.set_ylim(0, 100)
            self.ax.set_yticks([20, 40, 60, 80, 100])
            self.ax.set_yticklabels(['20', '40', '60', '80', '100'], fontsize=8, color='white')
            
            # 设置标签 - 白色
            self.ax.set_xticks(self.angles[:-1])
            self.ax.set_xticklabels(self.indicators, fontsize=9, color='white')
            
            # 网格线 - 白色
            self.ax.grid(True, color='white', alpha=0.2, linestyle='--')
            
            # 图例 - 深色背景
            self.ax.legend(loc='upper right', bbox_to_anchor=(1.3, 1.1), fontsize=8,
                          facecolor='#2C3E50', edgecolor='white', labelcolor='white')
            
            self.draw()
            
        except Exception as e:
            print(f"[健康指标雷达图] 更新数据错误: {e}")
    
    def clear_data(self):
        """清空数据"""
        self.values = [0] * self.num_indicators
        self._init_plot()


class HealthRiskFactorsChart(FigureCanvas):
    """
    健康风险因素对比图表
    显示各项健康风险因素的对比
    """
    
    def __init__(self, parent=None, width=5, height=2.5, dpi=100):
        """初始化健康风险因素对比图表"""
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#1A2332')  # 深蓝色背景
        super().__init__(self.fig)
        self.setParent(parent)
        
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#1A2332')  # 深蓝色背景
        self.fig.tight_layout(pad=2.0)
        
        # 风险因素名称
        self.factors = ['眨眼频率', '凝视稳定', '面部表情', '语音特征', '肢体活动', '心率稳定']
        
        # 初始化数据
        self.values = [0] * len(self.factors)
        
        # 初始化图表
        self._init_plot()
    
    def _init_plot(self):
        """初始化图表"""
        self.ax.clear()
        self.ax.set_facecolor('#1A2332')  # 深蓝色背景
        self.ax.set_title('健康风险因素对比', fontsize=10, fontweight='bold', color='white')
        
        # 设置x轴标签
        self.ax.set_xticks(range(len(self.factors)))
        self.ax.set_xticklabels(self.factors, fontsize=8, color='white', rotation=15, ha='right')
        
        # 设置y轴
        self.ax.set_ylabel('风险值', fontsize=9, color='white')
        self.ax.set_ylim(0, 100)
        self.ax.tick_params(colors='white', labelsize=8)
        
        # 网格线
        self.ax.grid(True, alpha=0.2, linestyle='--', color='white', axis='y')
        
        # 添加风险区域标识
        self.ax.axhspan(70, 100, alpha=0.1, color='#FF6B6B', label='高风险')
        self.ax.axhspan(40, 70, alpha=0.1, color='#FFB84D', label='中风险')
        self.ax.axhspan(0, 40, alpha=0.1, color='#4ECDC4', label='低风险')
        
        self.draw()
    
    def update_data(self, blink_score, gaze_score, facial_score, 
                   audio_score, body_score, heart_score):
        """更新数据"""
        try:
            self.values = [blink_score, gaze_score, facial_score, 
                          audio_score, body_score, heart_score]
            
            # 清空并重绘
            self.ax.clear()
            self.ax.set_facecolor('#1A2332')  # 深蓝色背景
            self.ax.set_title('健康风险因素对比', fontsize=10, fontweight='bold', color='white')
            
            # 计算风险值（分数越低，风险越高）
            risk_values = [100 - score for score in self.values]
            
            # 确定每个柱子的颜色
            colors = []
            for risk in risk_values:
                if risk >= 70:
                    colors.append('#FF6B6B')  # 高风险 - 红色
                elif risk >= 40:
                    colors.append('#FFB84D')  # 中风险 - 橙色
                else:
                    colors.append('#4ECDC4')  # 低风险 - 青色
            
            # 绘制柱状图
            bars = self.ax.bar(range(len(self.factors)), risk_values, 
                              color=colors, alpha=0.8, edgecolor='white', linewidth=1)
            
            # 在柱子上添加数值标签
            for i, (bar, value) in enumerate(zip(bars, risk_values)):
                height = bar.get_height()
                self.ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                           f'{value:.1f}%', ha='center', va='bottom',
                           fontsize=8, color='white', fontweight='bold')
            
            # 设置x轴标签
            self.ax.set_xticks(range(len(self.factors)))
            self.ax.set_xticklabels(self.factors, fontsize=8, color='white', rotation=15, ha='right')
            
            # 设置y轴
            self.ax.set_ylabel('风险值 (%)', fontsize=9, color='white')
            self.ax.set_ylim(0, 100)
            self.ax.tick_params(colors='white', labelsize=8)
            
            # 网格线
            self.ax.grid(True, alpha=0.2, linestyle='--', color='white', axis='y')
            
            # 添加风险区域标识
            self.ax.axhspan(70, 100, alpha=0.1, color='#FF6B6B')
            self.ax.axhspan(40, 70, alpha=0.1, color='#FFB84D')
            self.ax.axhspan(0, 40, alpha=0.1, color='#4ECDC4')
            
            self.draw()
            
        except Exception as e:
            print(f"[健康风险因素对比图] 更新数据错误: {e}")
    
    def clear_data(self):
        """清空数据"""
        self.values = [0] * len(self.factors)
        self._init_plot()

