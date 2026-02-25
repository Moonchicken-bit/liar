"""
实时异常提醒系统
在检测到异常时立即提醒用户
"""

from collections import deque
import time
from typing import Dict, List
from PyQt5.QtCore import QObject, pyqtSignal


class RealtimeAlertSystem(QObject):
    """实时异常提醒系统"""
    
    # 定义信号
    alert_signal = pyqtSignal(str, str, str)  # 时间、类型、严重程度
    
    def __init__(self):
        super().__init__()
        self.alert_history = deque(maxlen=100)
        self.last_alert_time = {}  # 防止重复提醒
        self.alert_cooldown = 5.0  # 同类型提醒间隔（秒）
        
    def check_and_alert(self, metrics: Dict):
        """
        检查指标并发出提醒
        
        Args:
            metrics: 包含所有模态指标的字典
        """
        current_time = time.time()
        timestamp = time.strftime('%H:%M:%S')
        
        # 1. 检查眨眼频率异常
        blink_rate = metrics.get('eye', {}).get('blink_rate', 15)
        if blink_rate > 30:
            self._emit_alert(timestamp, '眨眼频率异常（过高）', '高', current_time)
        elif blink_rate < 5:
            self._emit_alert(timestamp, '眨眼频率异常（过低）', '中', current_time)
        
        # 2. 检查凝视回避
        gaze_avoidance = metrics.get('eye', {}).get('gaze_avoidance', 0)
        if gaze_avoidance > 0.4:
            self._emit_alert(timestamp, '凝视回避明显', '中', current_time)
        
        # 3. 检查音调异常
        pitch_change = metrics.get('audio', {}).get('pitch', {}).get('pitch_change', 0)
        if abs(pitch_change) > 50:
            self._emit_alert(timestamp, '音调突然变化', '高', current_time)
        
        # 4. 检查长时间停顿
        pause_stats = metrics.get('audio', {}).get('pause', {})
        max_pause = pause_stats.get('max_pause_duration', 0)
        if max_pause > 3.0:
            self._emit_alert(timestamp, '出现长时间停顿', '中', current_time)
        
        # 5. 检查面部表情异常
        action_units = metrics.get('facial', {}).get('action_units', {})
        if action_units.get('AU4', 0) > 0.7:
            self._emit_alert(timestamp, '眉头紧锁（高压力）', '中', current_time)
        if action_units.get('AU23', 0) > 0.6:
            self._emit_alert(timestamp, '嘴唇紧抿（情绪抑制）', '中', current_time)
        
        # 6. 检查肢体异常
        body_abnormality = metrics.get('body', {}).get('abnormality_score', 0)
        if body_abnormality > 0.7:
            self._emit_alert(timestamp, '肢体动作异常', '高', current_time)
    
    def _emit_alert(self, timestamp: str, alert_type: str, severity: str, current_time: float):
        """
        发出提醒（带冷却时间）
        
        Args:
            timestamp: 时间戳字符串
            alert_type: 提醒类型
            severity: 严重程度
            current_time: 当前时间
        """
        # 检查冷却时间
        if alert_type in self.last_alert_time:
            if current_time - self.last_alert_time[alert_type] < self.alert_cooldown:
                return  # 还在冷却期，不发出提醒
        
        # 记录提醒
        self.alert_history.append({
            'timestamp': timestamp,
            'type': alert_type,
            'severity': severity
        })
        
        # 更新最后提醒时间
        self.last_alert_time[alert_type] = current_time
        
        # 发出信号
        self.alert_signal.emit(timestamp, alert_type, severity)
        
        # 打印到控制台
        severity_symbol = {'高': '🔴', '中': '🟡', '低': '🟢'}.get(severity, '⚪')
        print(f"{severity_symbol} [{timestamp}] {alert_type} (严重程度: {severity})")
    
    def get_alert_history(self) -> List[Dict]:
        """获取提醒历史"""
        return list(self.alert_history)
    
    def clear_history(self):
        """清空历史"""
        self.alert_history.clear()
        self.last_alert_time.clear()


if __name__ == '__main__':
    # 测试
    alert_system = RealtimeAlertSystem()
    
    # 模拟异常指标
    test_metrics = {
        'eye': {'blink_rate': 35, 'gaze_avoidance': 0.5},
        'audio': {'pitch': {'pitch_change': 60}, 'pause': {'max_pause_duration': 3.5}},
        'facial': {'action_units': {'AU4': 0.8, 'AU23': 0.7}},
        'body': {'abnormality_score': 0.75}
    }
    
    alert_system.check_and_alert(test_metrics)
    
    print("\n提醒历史:")
    for alert in alert_system.get_alert_history():
        print(f"  {alert}")
