"""
全局时间轴组件
显示视频中的所有异常事件，支持点击跳转
"""

from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt5.QtCore import Qt, pyqtSignal, QRect, QPoint
from PyQt5.QtGui import QPainter, QColor, QFont, QPen, QBrush
import math


class TimelineWidget(QWidget):
    """全局时间轴组件"""
    
    # 信号：时间跳转
    timeJumpRequested = pyqtSignal(float)  # 参数：时间（秒）
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(120)
        self.setMaximumHeight(150)
        
        # 时间轴数据
        self.duration = 0.0  # 视频总时长（秒）
        self.events = []  # 事件列表 [{'type': str, 'timestamp': float, 'severity': str, 'description': str}]
        self.current_time = 0.0  # 当前播放时间
        
        # 显示参数
        self.margin = 40  # 左右边距
        self.timeline_height = 30  # 时间轴高度
        self.event_height = 20  # 事件标记高度
        
        # 鼠标交互
        self.hovered_event = None
        self.dragging = False
        
    def set_duration(self, duration: float):
        """
        设置视频总时长
        
        Args:
            duration: 时长（秒）
        """
        self.duration = duration
        self.update()
    
    def set_events(self, events: list):
        """
        设置事件列表
        
        Args:
            events: 事件列表
        """
        self.events = sorted(events, key=lambda x: x.get('timestamp', 0))
        self.update()
    
    def set_current_time(self, time: float):
        """
        设置当前播放时间
        
        Args:
            time: 时间（秒）
        """
        self.current_time = time
        self.update()
    
    def paintEvent(self, event):
        """绘制时间轴"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        width = self.width()
        height = self.height()
        
        # 计算时间轴区域
        timeline_x = self.margin
        timeline_y = (height - self.timeline_height) // 2
        timeline_width = width - 2 * self.margin
        
        # 绘制背景
        painter.fillRect(0, 0, width, height, QColor(30, 30, 40))
        
        # 绘制时间轴轨道
        timeline_rect = QRect(timeline_x, timeline_y, timeline_width, self.timeline_height)
        painter.fillRect(timeline_rect, QColor(50, 50, 60))
        painter.setPen(QPen(QColor(100, 100, 120), 2))
        painter.drawRect(timeline_rect)
        
        if self.duration <= 0:
            return
        
        # 绘制时间刻度
        self._draw_time_marks(painter, timeline_x, timeline_y, timeline_width)
        
        # 绘制当前时间指示器
        if self.current_time > 0:
            self._draw_current_time_indicator(painter, timeline_x, timeline_y, timeline_width)
        
        # 绘制事件标记
        self._draw_events(painter, timeline_x, timeline_y, timeline_width)
        
        # 绘制标题
        painter.setPen(QPen(QColor(200, 200, 200)))
        painter.setFont(QFont('Arial', 10, QFont.Bold))
        painter.drawText(10, 20, "全局时间轴 - 异常事件")
    
    def _draw_time_marks(self, painter, x, y, width):
        """绘制时间刻度"""
        if self.duration <= 0:
            return
        
        painter.setPen(QPen(QColor(150, 150, 150), 1))
        painter.setFont(QFont('Arial', 8))
        
        # 计算刻度间隔（每10秒一个主刻度）
        major_interval = 10.0
        num_marks = int(self.duration / major_interval) + 1
        
        for i in range(num_marks):
            time_value = i * major_interval
            if time_value > self.duration:
                break
            
            # 计算位置
            pos_x = x + (time_value / self.duration) * width
            
            # 绘制主刻度线
            painter.drawLine(int(pos_x), y, int(pos_x), y + self.timeline_height)
            
            # 绘制时间标签
            time_str = self._format_time(time_value)
            painter.drawText(int(pos_x) - 20, y - 5, 40, 20, Qt.AlignCenter, time_str)
    
    def _draw_current_time_indicator(self, painter, x, y, width):
        """绘制当前时间指示器"""
        if self.duration <= 0:
            return
        
        pos_x = x + (self.current_time / self.duration) * width
        
        # 绘制红色指示线
        painter.setPen(QPen(QColor(255, 0, 0), 3))
        painter.drawLine(int(pos_x), y - 10, int(pos_x), y + self.timeline_height + 10)
        
        # 绘制指示三角形
        triangle_size = 8
        points = [
            QPoint(int(pos_x), y - 10),
            QPoint(int(pos_x) - triangle_size, y - 10 - triangle_size),
            QPoint(int(pos_x) + triangle_size, y - 10 - triangle_size)
        ]
        painter.setBrush(QBrush(QColor(255, 0, 0)))
        painter.setPen(Qt.NoPen)
        painter.drawPolygon(points)
    
    def _draw_events(self, painter, x, y, width):
        """绘制事件标记"""
        if self.duration <= 0:
            return
        
        # 按类型分组事件
        event_types = {
            'eye_abnormality': {'color': QColor(255, 200, 0), 'y_offset': -25},
            'micro_expression': {'color': QColor(255, 100, 100), 'y_offset': -5},
            'credibility_drop': {'color': QColor(255, 0, 0), 'y_offset': 15},
            'audio_pause': {'color': QColor(100, 200, 255), 'y_offset': 35}
        }
        
        for event in self.events:
            timestamp = event.get('timestamp', 0)
            event_type = event.get('type', 'unknown')
            severity = event.get('severity', 'medium')
            
            if timestamp < 0 or timestamp > self.duration:
                continue
            
            # 计算位置
            pos_x = x + (timestamp / self.duration) * width
            
            # 获取事件类型配置
            config = event_types.get(event_type, {'color': QColor(150, 150, 150), 'y_offset': 0})
            color = config['color']
            y_offset = config['y_offset']
            
            # 根据严重程度调整大小
            if severity == 'high':
                size = 12
            elif severity == 'medium':
                size = 8
            else:
                size = 6
            
            # 绘制事件标记（圆形）
            event_y = y + self.timeline_height // 2 + y_offset
            painter.setBrush(QBrush(color))
            painter.setPen(QPen(QColor(255, 255, 255), 1))
            painter.drawEllipse(int(pos_x) - size // 2, event_y - size // 2, size, size)
            
            # 如果是悬停的事件，显示描述
            if self.hovered_event == event:
                self._draw_event_tooltip(painter, event, int(pos_x), event_y)
    
    def _draw_event_tooltip(self, painter, event, x, y):
        """绘制事件提示框"""
        description = event.get('description', '未知事件')
        timestamp = event.get('timestamp', 0)
        time_str = self._format_time(timestamp)
        
        text = f"{time_str}\n{description}"
        
        # 计算文本大小
        font = QFont('Arial', 9)
        painter.setFont(font)
        metrics = painter.fontMetrics()
        text_rect = metrics.boundingRect(0, 0, 200, 0, Qt.AlignLeft, text)
        
        # 绘制背景
        tooltip_rect = QRect(x - text_rect.width() // 2, y - text_rect.height() - 30,
                            text_rect.width() + 10, text_rect.height() + 10)
        painter.setBrush(QBrush(QColor(50, 50, 60, 230)))
        painter.setPen(QPen(QColor(200, 200, 200), 1))
        painter.drawRect(tooltip_rect)
        
        # 绘制文本
        painter.setPen(QPen(QColor(255, 255, 255)))
        painter.drawText(tooltip_rect, Qt.AlignCenter, text)
    
    def _format_time(self, seconds: float) -> str:
        """格式化时间显示"""
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes:02d}:{secs:02d}"
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.LeftButton:
            # 计算点击位置对应的时间
            x = event.x()
            width = self.width()
            
            if self.margin <= x <= width - self.margin and self.duration > 0:
                timeline_width = width - 2 * self.margin
                relative_x = x - self.margin
                clicked_time = (relative_x / timeline_width) * self.duration
                
                # 检查是否点击了事件标记
                clicked_event = self._get_event_at_position(x, event.y())
                if clicked_event:
                    clicked_time = clicked_event.get('timestamp', clicked_time)
                
                # 发送跳转信号
                self.timeJumpRequested.emit(clicked_time)
                self.set_current_time(clicked_time)
    
    def mouseMoveEvent(self, event):
        """鼠标移动事件"""
        # 检查是否悬停在事件上
        hovered = self._get_event_at_position(event.x(), event.y())
        if hovered != self.hovered_event:
            self.hovered_event = hovered
            self.update()
    
    def _get_event_at_position(self, x, y) -> dict:
        """获取指定位置的事件"""
        if self.duration <= 0:
            return None
        
        width = self.width()
        if not (self.margin <= x <= width - self.margin):
            return None
        
        timeline_width = width - 2 * self.margin
        relative_x = x - self.margin
        clicked_time = (relative_x / timeline_width) * self.duration
        
        # 查找最近的事件（在5秒范围内）
        threshold = 5.0  # 5秒阈值
        
        for event in self.events:
            event_time = event.get('timestamp', 0)
            if abs(event_time - clicked_time) < threshold:
                # 检查Y坐标是否在事件标记范围内
                timeline_y = (self.height() - self.timeline_height) // 2
                event_y = timeline_y + self.timeline_height // 2
                
                # 允许一定的Y坐标容差
                if abs(y - event_y) < 30:
                    return event
        
        return None


