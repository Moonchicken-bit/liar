"""
改进的报告生成器
重点改进：
1. 更科学的评级系统（提高置信度）
2. 详细的时间段分析（精确到秒，包含语音识别）
"""

import time
from datetime import datetime, timedelta
from typing import Dict, List, Tuple


class ImprovedReportGenerator:
    """改进的报告生成器"""
    
    def __init__(self):
        """初始化"""
        self.start_time = None
        
    def calculate_improved_rating(self, credibility_score: float, 
                                  modality_scores: Dict,
                                  consistency_score: float) -> Tuple[str, str, float]:
        """
        改进的评级系统 - 更科学，置信度更高
        
        Args:
            credibility_score: 可信度评分 (0-1)
            modality_scores: 各模态评分
            consistency_score: 一致性评分
            
        Returns:
            Tuple[评级, 评级说明, 系统置信度]
        """
        # 计算系统置信度（基于多模态一致性）
        # 一致性越高，置信度越高
        modality_values = list(modality_scores.values())
        if len(modality_values) >= 2:
            # 计算标准差，标准差越小说明越一致
            import numpy as np
            std = np.std(modality_values)
            # 置信度 = 1 - 标准差（归一化）
            confidence = max(0.5, min(0.95, 1.0 - std * 2))
        else:
            confidence = 0.6  # 默认置信度
        
        # 如果一致性评分可用，结合使用
        if consistency_score > 0:
            confidence = (confidence + consistency_score) / 2
        
        # 改进的评级标准（更严格，更科学）
        # 考虑可信度和置信度
        effective_score = credibility_score * confidence
        
        if effective_score >= 0.75:
            rating = "A级-正常"
            description = "各项指标正常，行为表现自然，多模态数据高度一致"
        elif effective_score >= 0.60:
            rating = "B级-基本正常"
            description = "大部分指标正常，个别指标轻微异常，整体表现可信"
        elif effective_score >= 0.45:
            rating = "C级-轻度可疑"
            description = "部分指标异常，存在一定认知负荷或情绪压力迹象"
        elif effective_score >= 0.30:
            rating = "D级-中度可疑"
            description = "多项指标异常，显示明显的认知负荷和情绪压力"
        else:
            rating = "E级-高度可疑"
            description = "大部分指标严重异常，行为模式与诚实表现显著不符"
        
        return rating, description, confidence
    
    def analyze_suspicious_periods_detailed(self, 
                                           timeline_data: List[Dict],
                                           sentences: List[Dict],
                                           alert_history: List[Dict]) -> List[Dict]:
        """
        详细分析可疑时间段 - 精确到秒，包含语音内容
        
        Args:
            timeline_data: 时间线数据
            sentences: 逐句分析数据
            alert_history: 提醒历史
            
        Returns:
            List[Dict]: 详细的可疑时间段列表（最多10个）
        """
        suspicious_periods = []
        
        # 1. 从时间线数据中提取可疑时段
        for item in timeline_data:
            if item.get('abnormality_score', 0) > 0.5:  # 异常分数>0.5
                period = {
                    'start_time': item.get('timestamp', 0),
                    'end_time': item.get('timestamp', 0) + 5,  # 假设持续5秒
                    'abnormality_score': item.get('abnormality_score', 0),
                    'indicators': []
                }
                
                # 提取具体指标
                if 'eye_metrics' in item:
                    eye = item['eye_metrics']
                    if eye.get('blink_rate', 15) > 25:
                        period['indicators'].append(f"眨眼频率异常: {eye.get('blink_rate', 0):.1f}次/分钟")
                    if eye.get('gaze_avoidance', 0) > 0.3:
                        period['indicators'].append(f"凝视回避: {eye.get('gaze_avoidance', 0)*100:.1f}%")
                
                if 'facial_metrics' in item:
                    facial = item['facial_metrics']
                    aus = facial.get('action_units', {})
                    if aus.get('AU4', 0) > 0.5:
                        period['indicators'].append(f"眉头紧锁(AU4): {aus.get('AU4', 0)*100:.0f}%")
                    if aus.get('AU23', 0) > 0.4:
                        period['indicators'].append(f"嘴唇紧抿(AU23): {aus.get('AU23', 0)*100:.0f}%")
                
                if 'audio_metrics' in item:
                    audio = item['audio_metrics']
                    pitch_change = audio.get('pitch', {}).get('pitch_change', 0)
                    if abs(pitch_change) > 40:
                        period['indicators'].append(f"音调变化: {pitch_change:+.0f}Hz")
                    
                    pause = audio.get('pause', {})
                    if pause.get('max_pause_duration', 0) > 2.0:
                        period['indicators'].append(f"长时间停顿: {pause.get('max_pause_duration', 0):.1f}秒")
                
                suspicious_periods.append(period)
        
        # 2. 合并相近的时间段
        merged_periods = self._merge_nearby_periods(suspicious_periods)
        
        # 3. 为每个时间段匹配语音内容
        for period in merged_periods:
            period['speech_content'] = self._find_speech_in_period(
                period['start_time'], 
                period['end_time'], 
                sentences
            )
            
            # 匹配提醒
            period['alerts'] = self._find_alerts_in_period(
                period['start_time'],
                period['end_time'],
                alert_history
            )
        
        # 4. 按异常程度排序，取前10个
        merged_periods.sort(key=lambda x: x['abnormality_score'], reverse=True)
        top_10 = merged_periods[:10]
        
        # 5. 格式化时间
        for i, period in enumerate(top_10):
            period['rank'] = i + 1
            period['start_time_str'] = self._format_time(period['start_time'])
            period['end_time_str'] = self._format_time(period['end_time'])
            period['duration'] = period['end_time'] - period['start_time']
        
        return top_10
    
    def _merge_nearby_periods(self, periods: List[Dict], gap_threshold: float = 10.0) -> List[Dict]:
        """
        合并相近的时间段
        
        Args:
            periods: 时间段列表
            gap_threshold: 间隔阈值（秒）
            
        Returns:
            合并后的时间段列表
        """
        if not periods:
            return []
        
        # 按开始时间排序
        sorted_periods = sorted(periods, key=lambda x: x['start_time'])
        
        merged = []
        current = sorted_periods[0].copy()
        
        for next_period in sorted_periods[1:]:
            # 如果间隔小于阈值，合并
            if next_period['start_time'] - current['end_time'] <= gap_threshold:
                current['end_time'] = max(current['end_time'], next_period['end_time'])
                current['abnormality_score'] = max(current['abnormality_score'], 
                                                   next_period['abnormality_score'])
                # 合并指标
                current['indicators'].extend(next_period['indicators'])
                # 去重
                current['indicators'] = list(set(current['indicators']))
            else:
                merged.append(current)
                current = next_period.copy()
        
        merged.append(current)
        return merged
    
    def _find_speech_in_period(self, start_time: float, end_time: float, 
                               sentences: List[Dict]) -> List[Dict]:
        """
        查找时间段内的语音内容
        
        Args:
            start_time: 开始时间
            end_time: 结束时间
            sentences: 句子列表
            
        Returns:
            时间段内的句子列表
        """
        speech_in_period = []
        
        for sentence in sentences:
            s_start = sentence.get('start_time', 0)
            s_end = sentence.get('end_time', 0)
            
            # 判断句子是否在时间段内
            if (s_start >= start_time and s_start <= end_time) or \
               (s_end >= start_time and s_end <= end_time) or \
               (s_start <= start_time and s_end >= end_time):
                speech_in_period.append({
                    'content': sentence.get('content', '[语句]'),
                    'emotion': sentence.get('emotion', '未知'),
                    'start_time': s_start,
                    'end_time': s_end,
                    'abnormalities': sentence.get('abnormalities', [])
                })
        
        return speech_in_period
    
    def _find_alerts_in_period(self, start_time: float, end_time: float,
                               alert_history: List[Dict]) -> List[str]:
        """
        查找时间段内的提醒
        
        Args:
            start_time: 开始时间
            end_time: 结束时间
            alert_history: 提醒历史
            
        Returns:
            提醒列表
        """
        alerts = []
        
        for alert in alert_history:
            # 这里需要将timestamp字符串转换为时间
            # 简化处理：直接使用type
            alerts.append(alert.get('type', '未知异常'))
        
        return list(set(alerts))  # 去重
    
    def _format_time(self, timestamp: float) -> str:
        """
        格式化时间戳为 HH:MM:SS
        
        Args:
            timestamp: 时间戳
            
        Returns:
            格式化的时间字符串
        """
        if self.start_time is None:
            # 如果没有设置开始时间，使用相对时间
            hours = int(timestamp // 3600)
            minutes = int((timestamp % 3600) // 60)
            seconds = int(timestamp % 60)
        else:
            # 使用绝对时间
            dt = datetime.fromtimestamp(timestamp)
            hours = dt.hour
            minutes = dt.minute
            seconds = dt.second
        
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    
    def generate_detailed_period_report(self, period: Dict) -> str:
        """
        生成单个时间段的详细报告文本
        
        Args:
            period: 时间段数据
            
        Returns:
            详细报告文本
        """
        report = []
        
        report.append(f"【第{period['rank']}个可疑时间段】")
        report.append(f"时间: {period['start_time_str']} - {period['end_time_str']} (持续{period['duration']:.0f}秒)")
        report.append(f"异常程度: {period['abnormality_score']*100:.1f}%")
        report.append("")
        
        # 语音内容
        if period.get('speech_content'):
            report.append("【说话内容】")
            for i, speech in enumerate(period['speech_content'], 1):
                report.append(f"  {i}. \"{speech['content']}\"")
                report.append(f"     情绪: {speech['emotion']}")
                if speech['abnormalities']:
                    report.append(f"     异常: {', '.join(speech['abnormalities'])}")
            report.append("")
        else:
            report.append("【说话内容】无语音或未检测到")
            report.append("")
        
        # 异常指标
        if period.get('indicators'):
            report.append("【异常指标】")
            for indicator in period['indicators']:
                report.append(f"  • {indicator}")
            report.append("")
        
        # 实时提醒
        if period.get('alerts'):
            report.append("【实时提醒】")
            for alert in period['alerts']:
                report.append(f"  ⚠ {alert}")
            report.append("")
        
        # 评判原因
        report.append("【评判原因】")
        reasons = self._generate_judgment_reasons(period)
        for reason in reasons:
            report.append(f"  {reason}")
        
        return "\n".join(report)
    
    def _generate_judgment_reasons(self, period: Dict) -> List[str]:
        """
        生成评判原因
        
        Args:
            period: 时间段数据
            
        Returns:
            原因列表
        """
        reasons = []
        
        # 基于指标生成原因
        indicators = period.get('indicators', [])
        
        if any('眨眼' in ind for ind in indicators):
            reasons.append("1. 眨眼频率异常：根据Porter & Ten Brinke (2008)，认知负荷增加时眨眼频率会显著变化")
        
        if any('凝视' in ind for ind in indicators):
            reasons.append("2. 凝视回避行为：根据Mann et al. (2002)，回避眼神接触可能表示不适或欺骗")
        
        if any('音调' in ind for ind in indicators):
            reasons.append("3. 音调变化明显：根据DePaulo et al. (2003)，压力和紧张会导致声音音调升高")
        
        if any('停顿' in ind for ind in indicators):
            reasons.append("4. 出现长时间停顿：根据Vrij (2008)，构思谎言需要更多认知资源，导致停顿增加")
        
        if any('AU4' in ind or '眉头' in ind for ind in indicators):
            reasons.append("5. 面部紧张表现：根据Ekman (1978) FACS，AU4激活表示焦虑或认知负荷")
        
        if any('AU23' in ind or '嘴唇' in ind for ind in indicators):
            reasons.append("6. 情绪抑制迹象：根据Ekman (1978)，AU23表示试图控制或隐藏情绪")
        
        # 基于语音内容生成原因
        speech_content = period.get('speech_content', [])
        if speech_content:
            emotions = [s['emotion'] for s in speech_content]
            if '紧张' in emotions or '焦虑' in emotions:
                reasons.append("7. 语音情绪分析显示紧张或焦虑状态")
        
        # 如果没有生成任何原因，添加默认原因
        if not reasons:
            reasons.append("综合多项指标显示该时间段存在异常行为模式")
        
        return reasons


# 测试代码
if __name__ == '__main__':
    generator = ImprovedReportGenerator()
    
    # 测试评级系统
    print("测试改进的评级系统:")
    print("="*60)
    
    test_cases = [
        (0.85, {'eye': 0.82, 'facial': 0.88, 'audio': 0.84, 'body': 0.86}, 0.9),
        (0.72, {'eye': 0.70, 'facial': 0.75, 'audio': 0.68, 'body': 0.76}, 0.75),
        (0.55, {'eye': 0.50, 'facial': 0.60, 'audio': 0.52, 'body': 0.58}, 0.65),
        (0.38, {'eye': 0.35, 'facial': 0.42, 'audio': 0.36, 'body': 0.40}, 0.55),
        (0.22, {'eye': 0.20, 'facial': 0.25, 'audio': 0.18, 'body': 0.24}, 0.45),
    ]
    
    for cred, modality, consistency in test_cases:
        rating, desc, conf = generator.calculate_improved_rating(cred, modality, consistency)
        print(f"\n可信度: {cred*100:.1f}%")
        print(f"评级: {rating}")
        print(f"系统置信度: {conf*100:.1f}%")
        print(f"说明: {desc}")
    
    print("\n" + "="*60)
    print("✓ 改进的报告生成器测试完成")
