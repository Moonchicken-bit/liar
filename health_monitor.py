"""
简化的健康风险监测模块
用于分析抑郁症和猝死风险概率
"""

import config
import numpy as np
from typing import Dict, Any


class HealthRiskMonitor:
    """简化的健康风险监测器"""
    
    def __init__(self):
        """初始化健康风险监测器"""
        self.depression_history = []
        self.sudden_death_history = []
        
    def analyze_depression_risk(self, eye_metrics: Dict, facial_metrics: Dict, 
                              audio_metrics: Dict, body_metrics: Dict) -> Dict[str, Any]:
        """分析抑郁症风险"""
        try:
            # 获取基础指标
            blink_rate = eye_metrics.get('blink_rate', 15.0)
            gaze_avoidance = eye_metrics.get('gaze_avoidance', 0.0)
            
            # 面部表情指标 - 从action_units中获取
            action_units = facial_metrics.get('action_units', {})
            au4_intensity = action_units.get('AU4', 0.0)  # 眉头紧锁
            au15_intensity = action_units.get('AU15', 0.0)  # 嘴角下拉
            au23_intensity = action_units.get('AU23', 0.0)  # 嘴唇紧抿
            
            # 语音指标
            speech_rate = audio_metrics.get('speech_rate', 150.0)
            pitch_variability = audio_metrics.get('pitch_variability', 0.2)
            
            # 肢体指标
            posture_change = body_metrics.get('posture_change', 0.1)
            arm_activity = body_metrics.get('arm_activity', 0.1)
            
            # 计算抑郁症风险因子
            risk_factors = []
            key_indicators = []  # 关键指标列表
            
            # 眨眼频率过低
            if blink_rate < 8.0:
                risk_factors.append(0.3)
                key_indicators.append(f'眨眼频率过低({blink_rate:.1f}次/分)')
            
            # 凝视回避
            if gaze_avoidance > 0.3:
                risk_factors.append(0.25)
                key_indicators.append('凝视方向回避')
            
            # 面部表情消极
            if au4_intensity > 0.3:
                risk_factors.append(0.2)
                key_indicators.append('眉头紧锁(AU4)')
            if au15_intensity > 0.2:
                risk_factors.append(0.15)
                key_indicators.append('嘴角下拉(AU15)')
            if au23_intensity > 0.2:
                risk_factors.append(0.15)
                key_indicators.append('嘴唇紧抿(AU23)')
            
            # 语速过慢
            if speech_rate < 100.0:
                risk_factors.append(0.2)
                key_indicators.append(f'语速过慢({speech_rate:.0f}字/分)')
            
            # 音调变化平坦
            if pitch_variability < 0.1:
                risk_factors.append(0.15)
                key_indicators.append('音调变化少')
            
            # 姿势变化少
            if posture_change < 0.1:
                risk_factors.append(0.1)
                key_indicators.append('姿势变化少')
            
            # 手臂活动减少
            if arm_activity < 0.1:
                risk_factors.append(0.1)
                key_indicators.append('手臂活动减少')
            
            # 计算风险百分比
            risk_percentage = min(sum(risk_factors) * 100, 95.0)
            
            # 确定风险等级
            if risk_percentage >= 70:
                risk_level = "高风险"
            elif risk_percentage >= 40:
                risk_level = "中风险"
            elif risk_percentage >= 20:
                risk_level = "低风险"
            else:
                risk_level = "正常"
            
            # 生成预警信息
            if risk_percentage >= 50:
                warning = f"检测到{risk_level}抑郁症风险，建议关注心理健康"
            else:
                warning = "心理健康状态良好"
            
            result = {
                'risk_percentage': risk_percentage,
                'risk_level': risk_level,
                'warning': warning,
                'risk_factors': len(risk_factors),
                'key_indicators': key_indicators,  # 添加关键指标列表
                'trend': 'stable'
            }
            
            # 记录历史
            self.depression_history.append(result)
            
            # 调试输出
            if len(self.depression_history) <= 3:
                print(f"[健康监测] 抑郁症风险分析 #{len(self.depression_history)}: {result['risk_percentage']:.1f}%, 指标数: {len(result['key_indicators'])}")
            
            return result
            
        except Exception as e:
            print(f"抑郁症风险分析错误: {e}")
            import traceback
            traceback.print_exc()
            return {
                'risk_percentage': 0.0,
                'risk_level': '正常',
                'warning': '分析数据不足',
                'risk_factors': 0,
                'key_indicators': [],  # 添加空列表
                'trend': 'stable'
            }
    
    def analyze_sudden_death_risk(self, eye_metrics: Dict, facial_metrics: Dict,
                                audio_metrics: Dict, body_metrics: Dict) -> Dict[str, Any]:
        """分析猝死风险"""
        try:
            # 获取基础指标
            pupil_change = eye_metrics.get('pupil_change_rate', 0.0)
            
            # 面部表情指标 - 从action_units中获取
            action_units = facial_metrics.get('action_units', {})
            au4_intensity = action_units.get('AU4', 0.0)  # 眉头紧锁
            
            # 语音指标
            pitch_variability = audio_metrics.get('pitch_variability', 0.2)
            
            # 肢体指标
            shoulder_tension = body_metrics.get('shoulder_tension', 0.0)
            arm_activity = body_metrics.get('arm_activity', 0.1)
            posture_change = body_metrics.get('posture_change', 0.1)
            
            # 计算猝死风险因子
            risk_factors = []
            key_indicators = []  # 关键指标列表
            
            # 瞳孔变化率过高
            if pupil_change > 0.3:
                risk_factors.append(0.3)
                key_indicators.append(f'瞳孔变化率过高({pupil_change:.1%})')
            
            # AU4持续高强度
            if au4_intensity > 0.4:
                risk_factors.append(0.25)
                key_indicators.append('眉头持续紧锁(AU4)')
            
            # 音调变化平坦
            if pitch_variability < 0.05:
                risk_factors.append(0.2)
                key_indicators.append('音调变化极少')
            
            # 肩部紧张度高
            if shoulder_tension > 0.3:
                risk_factors.append(0.2)
                key_indicators.append('肩部紧张度高')
            
            # 手臂活动低下
            if arm_activity < 0.05:
                risk_factors.append(0.15)
                key_indicators.append('手臂活动极少')
            
            # 姿势变化低下
            if posture_change < 0.05:
                risk_factors.append(0.15)
                key_indicators.append('姿势僵硬')
            
            # 计算风险百分比
            risk_percentage = min(sum(risk_factors) * 100, 90.0)
            
            # 确定风险等级
            if risk_percentage >= 60:
                risk_level = "高风险"
            elif risk_percentage >= 30:
                risk_level = "中风险"
            elif risk_percentage >= 15:
                risk_level = "低风险"
            else:
                risk_level = "正常"
            
            # 生成预警信息
            if risk_percentage >= 40:
                warning = f"检测到{risk_level}猝死风险，建议及时就医检查"
            else:
                warning = "心血管状态正常"
            
            result = {
                'risk_percentage': risk_percentage,
                'risk_level': risk_level,
                'warning': warning,
                'risk_factors': len(risk_factors),
                'key_indicators': key_indicators,  # 添加关键指标列表
                'trend': 'stable'
            }
            
            # 记录历史
            self.sudden_death_history.append(result)
            
            # 调试输出
            if len(self.sudden_death_history) <= 3:
                print(f"[健康监测] 猝死风险分析 #{len(self.sudden_death_history)}: {result['risk_percentage']:.1f}%, 指标数: {len(result['key_indicators'])}")
            
            return result
            
        except Exception as e:
            print(f"猝死风险分析错误: {e}")
            import traceback
            traceback.print_exc()
            return {
                'risk_percentage': 0.0,
                'risk_level': '正常',
                'warning': '分析数据不足',
                'risk_factors': 0,
                'key_indicators': [],  # 添加空列表
                'trend': 'stable'
            }
    
    def get_health_summary(self) -> Dict[str, Any]:
        """获取健康状态总结"""
        try:
            # 计算整体风险
            if self.depression_history and self.sudden_death_history:
                avg_depression = np.mean([h['risk_percentage'] for h in self.depression_history[-10:]])
                avg_sudden_death = np.mean([h['risk_percentage'] for h in self.sudden_death_history[-10:]])
                overall_risk = (avg_depression + avg_sudden_death) / 2
            else:
                overall_risk = 0.0
            
            return {
                'overall_risk_percentage': overall_risk,
                'depression_risk': self.depression_history[-1] if self.depression_history else {
                    'risk_percentage': 0.0,
                    'risk_level': '正常',
                    'warning': '数据不足',
                    'key_indicators': []  # 添加默认空列表
                },
                'sudden_death_risk': self.sudden_death_history[-1] if self.sudden_death_history else {
                    'risk_percentage': 0.0,
                    'risk_level': '正常',
                    'warning': '数据不足',
                    'key_indicators': []  # 添加默认空列表
                }
            }
            
        except Exception as e:
            print(f"获取健康总结错误: {e}")
            return {
                'overall_risk_percentage': 0.0,
                'depression_risk': {
                    'risk_percentage': 0.0,
                    'risk_level': '正常',
                    'warning': '分析异常',
                    'key_indicators': []  # 添加默认空列表
                },
                'sudden_death_risk': {
                    'risk_percentage': 0.0,
                    'risk_level': '正常',
                    'warning': '分析异常',
                    'key_indicators': []  # 添加默认空列表
                }
            }

