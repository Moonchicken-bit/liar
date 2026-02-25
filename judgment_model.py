"""
综合研判模型
整合多模态分析结果，给出最终的可信度评分和研判结论

学术依据：
1. 多模态融合基于 Ekman, P. (2009). Telling Lies: Clues to Deceit in the Marketplace, Politics, and Marriage.
2. 贝叶斯决策理论应用于测谎：Bond, C. F., & DePaulo, B. M. (2006). Accuracy of deception judgments.
3. 综合评分方法参考 Vrij, A., et al. (2010). Outsmarting the liars: The benefit of asking unanticipated questions.
"""

import numpy as np
from collections import deque
import time
from typing import Dict, List, Tuple
import config


class JudgmentModel:
    """
    综合研判模型
    基于多模态生理与行为特征进行撒谎研判
    
    重要说明：
    根据 Bond & DePaulo (2006)，人类测谎的准确率仅略高于随机猜测（约54%）
    本系统应作为辅助工具，而非绝对判断依据
    """
    
    def __init__(self):
        """初始化研判模型"""
        # 可信度评分历史
        self.credibility_history = deque(maxlen=config.BUFFER_SIZE)
        
        # 各模态的异常评分历史
        self.eye_score_history = deque(maxlen=config.BUFFER_SIZE)
        self.facial_score_history = deque(maxlen=config.BUFFER_SIZE)
        self.audio_score_history = deque(maxlen=config.BUFFER_SIZE)
        
        # 研判结论历史
        self.judgment_history = deque(maxlen=100)
        
        # 当前研判结果
        self.current_judgment = None  # 存储最新的判断结果
        
        # 模态权重（从config加载）
        self.weights = config.JUDGMENT_WEIGHTS
        
        # 基线可信度（初始假设为诚实）
        self.baseline_credibility = 1.0
        
        # 时间窗口统计
        self.time_windows = {
            'short': 10,   # 10秒短期窗口
            'medium': 30,  # 30秒中期窗口
            'long': 60     # 60秒长期窗口
        }
        
        # 时间段分析数据
        self.timeline_analysis = []
        self.suspicious_periods = []
        self.evidence_timeline = []
        
    def calculate_weighted_score(self, eye_abnormality: float, 
                                 facial_abnormality: float,
                                 audio_abnormality: float,
                                 head_abnormality: float = None) -> float:
        """
        计算加权异常评分
        
        根据多项研究（Vrij 2008, Ekman 2009），不同模态的权重应有所区别：
        - 面部表情：35%（最可靠的非语言线索）
        - 眼部行为：30%（难以有意识控制）
        - 语音特征：20%（较容易被察觉但仍有价值）
        - 头部运动：15%（辅助指标）
        
        Args:
            eye_abnormality: 眼部行为异常评分 (0-1)
            facial_abnormality: 面部表情异常评分 (0-1)
            audio_abnormality: 语音特征异常评分 (0-1)
            head_abnormality: 头部运动异常评分 (0-1, 可选)
            
        Returns:
            float: 综合异常评分 (0-1)
        """
        # 如果头部运动未单独评分，包含在面部评分中
        if head_abnormality is None:
            head_abnormality = facial_abnormality
        
        # 加权求和
        weighted_abnormality = (
            eye_abnormality * self.weights['eye_behavior'] +
            facial_abnormality * self.weights['facial_expression'] +
            head_abnormality * self.weights['head_movement'] +
            audio_abnormality * self.weights['audio_features']
        )
        
        return weighted_abnormality
    
    def calculate_credibility_score(self, weighted_abnormality: float) -> float:
        """
        将异常评分转换为可信度评分
        
        可信度 = 1 - 异常度
        
        Args:
            weighted_abnormality: 综合异常评分 (0-1)
            
        Returns:
            float: 可信度评分 (0-1)，1表示完全可信，0表示完全不可信
        """
        credibility = 1.0 - weighted_abnormality
        
        # 应用平滑处理，避免过于敏感
        # 使用指数移动平均
        if len(self.credibility_history) > 0:
            last_credibility = self.credibility_history[-1]['score']
            # 平滑系数：0.3表示新数据占30%，历史数据占70%
            credibility = 0.3 * credibility + 0.7 * last_credibility
        
        return credibility
    
    def get_judgment_label(self, credibility: float) -> Tuple[str, str]:
        """
        根据可信度评分给出研判结论
        
        分类标准基于 Vrij (2008) 的建议：
        - 高可信度 (>0.7): 诚实
        - 中等可信度 (0.4-0.7): 疑似撒谎
        - 低可信度 (<0.4): 高度疑似撒谎
        
        Args:
            credibility: 可信度评分
            
        Returns:
            Tuple[str, str]: (结论标签, 结论描述)
        """
        if credibility >= config.CREDIBILITY_THRESHOLDS['honest']:
            return ('诚实', '行为模式正常，未检测到明显欺骗指标')
        elif credibility >= config.CREDIBILITY_THRESHOLDS['suspicious']:
            return ('疑似撒谎', '检测到部分异常行为模式，建议进一步观察')
        else:
            return ('高度疑似撒谎', '检测到多项显著异常指标，高度疑似欺骗')
    
    def analyze_timeline(self, current_time: float) -> List[Dict]:
        """
        分析时间段内的可疑行为模式
        
        Args:
            current_time: 当前时间戳
            
        Returns:
            List[Dict]: 可疑时间段列表
        """
        suspicious_periods = []
        
        # 分析最近30秒的数据
        recent_data = []
        for i, data in enumerate(self.timeline_analysis):
            if current_time - data['timestamp'] <= 30:  # 30秒窗口
                recent_data.append(data)
        
        if len(recent_data) < 10:  # 数据不足
            return suspicious_periods
        
        # 检测可疑时间段
        window_size = 5  # 5秒窗口
        for i in range(len(recent_data) - window_size + 1):
            window_data = recent_data[i:i + window_size]
            
            # 计算窗口内的平均异常评分
            avg_eye_abnormality = np.mean([d['eye_abnormality'] for d in window_data])
            avg_facial_abnormality = np.mean([d['facial_abnormality'] for d in window_data])
            avg_audio_abnormality = np.mean([d['audio_abnormality'] for d in window_data])
            avg_credibility = np.mean([d['credibility'] for d in window_data])
            
            # 判断是否为可疑时间段
            is_suspicious = (
                avg_credibility < config.CREDIBILITY_THRESHOLDS['suspicious'] or
                avg_eye_abnormality > 0.4 or
                avg_facial_abnormality > 0.4 or
                avg_audio_abnormality > 0.4
            )
            
            if is_suspicious:
                start_time = window_data[0]['timestamp']
                end_time = window_data[-1]['timestamp']
                
                # 检查是否已经存在重叠的时间段
                is_duplicate = self.is_duplicate_period(start_time, end_time)
                
                if not is_duplicate:
                    # 收集证据
                    evidence = self.collect_evidence(window_data)
                    
                    # 计算窗口内的详细指标平均值（用于PDF报告）
                    avg_blink_rate = np.mean([d.get('blink_rate', 0) for d in window_data])
                    avg_pupil_change = np.mean([d.get('pupil_change_rate', 0) for d in window_data])
                    avg_au4 = np.mean([d.get('au4', 0) for d in window_data])
                    avg_au12 = np.mean([d.get('au12', 0) for d in window_data])
                    avg_au14 = np.mean([d.get('au14', 0) for d in window_data])
                    avg_au15 = np.mean([d.get('au15', 0) for d in window_data])
                    avg_au23 = np.mean([d.get('au23', 0) for d in window_data])
                    avg_pitch_change = np.mean([d.get('pitch_change', 0) for d in window_data])
                    avg_pause_count = np.mean([d.get('pause_count', 0) for d in window_data])
                    avg_body_abnormality = np.mean([d.get('body_abnormality', 0) for d in window_data])
                    avg_heart_abnormality = np.mean([d.get('heart_abnormality', 0) for d in window_data])
                    avg_hand_to_face = np.mean([d.get('hand_to_face', 0) for d in window_data])
                    avg_posture_change = np.mean([d.get('posture_change', 0) for d in window_data])
                    avg_heart_rate = np.mean([d.get('heart_rate', 0) for d in window_data])
                    
                    # 获取最常见的凝视方向
                    gaze_directions = [d.get('gaze_direction', 'center') for d in window_data]
                    most_common_gaze = max(set(gaze_directions), key=gaze_directions.count)
                    
                    suspicious_period = {
                        'start_time': start_time,
                        'end_time': end_time,
                        'duration': end_time - start_time,
                        'credibility': avg_credibility,
                        'eye_abnormality': avg_eye_abnormality,
                        'facial_abnormality': avg_facial_abnormality,
                        'audio_abnormality': avg_audio_abnormality,
                        'body_abnormality': avg_body_abnormality,
                        'heart_abnormality': avg_heart_abnormality,
                        'evidence': evidence,
                        'severity': self.calculate_severity(avg_credibility, avg_eye_abnormality, 
                                                           avg_facial_abnormality, avg_audio_abnormality),
                        # 添加详细指标（供PDF报告使用）
                        'blink_rate': avg_blink_rate,
                        'pupil_change': avg_pupil_change,
                        'gaze_direction': most_common_gaze,
                        'au4': avg_au4,
                        'au12': avg_au12,
                        'au14': avg_au14,
                        'au15': avg_au15,
                        'au23': avg_au23,
                        'pitch_change': avg_pitch_change,
                        'pause_count': avg_pause_count,
                        'hand_to_face': avg_hand_to_face,
                        'posture_change': avg_posture_change,
                        'heart_rate': avg_heart_rate
                    }
                    
                    suspicious_periods.append(suspicious_period)
        
        return suspicious_periods
    
    def is_duplicate_period(self, start_time: float, end_time: float, overlap_threshold: float = 2.0) -> bool:
        """
        检查是否存在重叠的可疑时间段
        
        Args:
            start_time: 开始时间
            end_time: 结束时间
            overlap_threshold: 重叠阈值（秒）
            
        Returns:
            bool: 是否存在重叠
        """
        for existing_period in self.suspicious_periods:
            existing_start = existing_period['start_time']
            existing_end = existing_period['end_time']
            
            # 检查时间重叠
            if (start_time <= existing_end + overlap_threshold and 
                end_time >= existing_start - overlap_threshold):
                return True
        
        return False
    
    def collect_evidence(self, window_data: List[Dict]) -> Dict:
        """
        收集时间段内的具体证据
        
        Args:
            window_data: 时间段内的数据
            
        Returns:
            Dict: 证据详情
        """
        evidence = {
            'eye_evidence': [],
            'facial_evidence': [],
            'audio_evidence': [],
            'behavioral_patterns': []
        }
        
        # 计算窗口内的平均值和最值
        avg_eye_abnormality = np.mean([d['eye_abnormality'] for d in window_data])
        avg_facial_abnormality = np.mean([d['facial_abnormality'] for d in window_data])
        avg_audio_abnormality = np.mean([d['audio_abnormality'] for d in window_data])
        avg_credibility = np.mean([d['credibility'] for d in window_data])
        
        # 收集眼部证据
        if avg_eye_abnormality > 0.3:
            eye_evidence = self.analyze_eye_evidence_for_window(window_data, avg_eye_abnormality)
            if eye_evidence:
                evidence['eye_evidence'].append(eye_evidence)
        
        # 收集面部证据
        if avg_facial_abnormality > 0.3:
            facial_evidence = self.analyze_facial_evidence_for_window(window_data, avg_facial_abnormality)
            if facial_evidence:
                evidence['facial_evidence'].append(facial_evidence)
        
        # 收集语音证据
        if avg_audio_abnormality > 0.3:
            audio_evidence = self.analyze_audio_evidence_for_window(window_data, avg_audio_abnormality)
            if audio_evidence:
                evidence['audio_evidence'].append(audio_evidence)
        
        # 添加行为模式分析
        behavioral_patterns = self.analyze_behavioral_patterns(window_data)
        if behavioral_patterns:
            evidence['behavioral_patterns'] = behavioral_patterns
        
        return evidence
    
    def analyze_eye_evidence(self, data: Dict) -> Dict:
        """分析眼部证据"""
        evidence = {}
        
        # 眨眼频率异常
        if 'blink_rate' in data and data['blink_rate'] > 25:
            evidence['blink_rate'] = {
                'value': data['blink_rate'],
                'normal_range': '10-20次/分钟',
                'description': '眨眼频率显著增加，可能表示认知负荷或紧张'
            }
        
        # 凝视方向异常
        if 'gaze_direction' in data and data['gaze_direction'] != 'center':
            evidence['gaze_direction'] = {
                'value': data['gaze_direction'],
                'description': f'凝视方向偏向{data["gaze_direction"]}，可能表示回避或思考'
            }
        
        # 瞳孔变化异常
        if 'pupil_change_rate' in data and data['pupil_change_rate'] > 0.15:
            evidence['pupil_change'] = {
                'value': f"{data['pupil_change_rate']*100:.1f}%",
                'description': '瞳孔变化率异常，可能表示情绪波动或认知负荷'
            }
        
        return evidence if evidence else None
    
    def analyze_eye_evidence_for_window(self, window_data: List[Dict], avg_abnormality: float) -> Dict:
        """分析窗口内的眼部证据"""
        evidence = {}
        
        # 计算窗口内的统计值
        blink_rates = [d.get('blink_rate', 0) for d in window_data if 'blink_rate' in d]
        gaze_directions = [d.get('gaze_direction', 'center') for d in window_data if 'gaze_direction' in d]
        pupil_changes = [d.get('pupil_change_rate', 0) for d in window_data if 'pupil_change_rate' in d]
        
        if blink_rates:
            avg_blink_rate = np.mean(blink_rates)
            max_blink_rate = np.max(blink_rates)
            if avg_blink_rate > 25 or max_blink_rate > 30:
                evidence['blink_rate'] = {
                    'value': f"{avg_blink_rate:.1f}次/分钟 (峰值: {max_blink_rate:.1f})",
                    'normal_range': '10-20次/分钟',
                    'description': '眨眼频率显著增加，可能表示认知负荷或紧张'
                }
        
        if gaze_directions:
            # 统计凝视方向分布
            direction_counts = {}
            for direction in gaze_directions:
                direction_counts[direction] = direction_counts.get(direction, 0) + 1
            
            most_common_direction = max(direction_counts, key=direction_counts.get)
            if most_common_direction != 'center' and direction_counts[most_common_direction] > len(gaze_directions) * 0.6:
                evidence['gaze_direction'] = {
                    'value': f"{most_common_direction} ({direction_counts[most_common_direction]}/{len(gaze_directions)}次)",
                    'description': f'凝视方向偏向{most_common_direction}，可能表示回避或思考'
                }
        
        if pupil_changes:
            avg_pupil_change = np.mean(pupil_changes)
            max_pupil_change = np.max(pupil_changes)
            if avg_pupil_change > 0.15 or max_pupil_change > 0.25:
                evidence['pupil_change'] = {
                    'value': f"{avg_pupil_change*100:.1f}% (峰值: {max_pupil_change*100:.1f}%)",
                    'description': '瞳孔变化率异常，可能表示情绪波动或认知负荷'
                }
        
        return evidence if evidence else None
    
    def analyze_facial_evidence_for_window(self, window_data: List[Dict], avg_abnormality: float) -> Dict:
        """分析窗口内的面部证据"""
        evidence = {}
        
        # 计算窗口内的AU统计值
        au4_values = [d.get('au4', 0) for d in window_data if 'au4' in d]
        au14_values = [d.get('au14', 0) for d in window_data if 'au14' in d]
        au15_values = [d.get('au15', 0) for d in window_data if 'au15' in d]
        au23_values = [d.get('au23', 0) for d in window_data if 'au23' in d]
        
        if au4_values:
            avg_au4 = np.mean(au4_values)
            max_au4 = np.max(au4_values)
            if avg_au4 > 0.3 or max_au4 > 0.5:
                evidence['au4'] = {
                    'value': f"{avg_au4:.2f} (峰值: {max_au4:.2f})",
                    'description': '眉头紧锁，可能表示紧张、思考或困惑'
                }
        
        if au14_values:
            avg_au14 = np.mean(au14_values)
            max_au14 = np.max(au14_values)
            if avg_au14 > 0.3 or max_au14 > 0.5:
                evidence['au14'] = {
                    'value': f"{avg_au14:.2f} (峰值: {max_au14:.2f})",
                    'description': '嘴角收紧，可能表示紧张或控制情绪'
                }
        
        if au15_values:
            avg_au15 = np.mean(au15_values)
            max_au15 = np.max(au15_values)
            if avg_au15 > 0.3 or max_au15 > 0.5:
                evidence['au15'] = {
                    'value': f"{avg_au15:.2f} (峰值: {max_au15:.2f})",
                    'description': '嘴角下拉，可能表示负面情绪或不满'
                }
        
        if au23_values:
            avg_au23 = np.mean(au23_values)
            max_au23 = np.max(au23_values)
            if avg_au23 > 0.3 or max_au23 > 0.5:
                evidence['au23'] = {
                    'value': f"{avg_au23:.2f} (峰值: {max_au23:.2f})",
                    'description': '嘴唇紧抿，可能表示紧张或试图控制情绪'
                }
        
        return evidence if evidence else None
    
    def analyze_audio_evidence_for_window(self, window_data: List[Dict], avg_abnormality: float) -> Dict:
        """分析窗口内的语音证据"""
        evidence = {}
        
        # 计算窗口内的语音统计值
        pitch_changes = [d.get('pitch_change', 0) for d in window_data if 'pitch_change' in d]
        pause_counts = [d.get('pause_count', 0) for d in window_data if 'pause_count' in d]
        pause_durations = [d.get('avg_pause_duration', 0) for d in window_data if 'avg_pause_duration' in d]
        
        if pitch_changes:
            avg_pitch_change = np.mean(pitch_changes)
            max_pitch_change = np.max(np.abs(pitch_changes))
            if max_pitch_change > 50:
                evidence['pitch_change'] = {
                    'value': f"{avg_pitch_change:+.1f} Hz (最大变化: {max_pitch_change:.1f} Hz)",
                    'description': '音调变化异常，可能表示情绪波动或紧张'
                }
        
        if pause_counts:
            avg_pause_count = np.mean(pause_counts)
            max_pause_count = np.max(pause_counts)
            if avg_pause_count > 8 or max_pause_count > 12:
                evidence['pause_frequency'] = {
                    'value': f"{avg_pause_count:.1f}次/分钟 (峰值: {max_pause_count}次)",
                    'description': '停顿频率增加，可能表示思考或犹豫'
                }
        
        if pause_durations:
            avg_pause_duration = np.mean(pause_durations)
            max_pause_duration = np.max(pause_durations)
            if avg_pause_duration > 2.0 or max_pause_duration > 3.0:
                evidence['pause_duration'] = {
                    'value': f"{avg_pause_duration:.1f}秒 (最长: {max_pause_duration:.1f}秒)",
                    'description': '停顿时长增加，可能表示思考或组织语言'
                }
        
        return evidence if evidence else None
    
    def analyze_behavioral_patterns(self, window_data: List[Dict]) -> List[str]:
        """分析行为模式"""
        patterns = []
        
        # 分析可信度趋势
        credibility_values = [d['credibility'] for d in window_data]
        if len(credibility_values) >= 3:
            # 计算趋势
            x = np.arange(len(credibility_values))
            slope = np.polyfit(x, credibility_values, 1)[0]
            
            if slope < -0.05:
                patterns.append("可信度持续下降")
            elif slope > 0.05:
                patterns.append("可信度逐渐恢复")
            else:
                patterns.append("可信度保持稳定")
        
        # 分析异常模式
        eye_abnormalities = [d['eye_abnormality'] for d in window_data]
        facial_abnormalities = [d['facial_abnormality'] for d in window_data]
        audio_abnormalities = [d['audio_abnormality'] for d in window_data]
        
        if np.mean(eye_abnormalities) > 0.5:
            patterns.append("眼部行为持续异常")
        if np.mean(facial_abnormalities) > 0.5:
            patterns.append("面部表情持续异常")
        if np.mean(audio_abnormalities) > 0.5:
            patterns.append("语音特征持续异常")
        
        return patterns
    
    def analyze_facial_evidence(self, data: Dict) -> Dict:
        """分析面部证据"""
        evidence = {}
        
        # AU4 眉头紧锁
        if 'au4' in data and data['au4'] > 0.3:
            evidence['au4'] = {
                'value': data['au4'],
                'description': '眉头紧锁，可能表示紧张、思考或困惑'
            }
        
        # AU14 嘴角收紧
        if 'au14' in data and data['au14'] > 0.3:
            evidence['au14'] = {
                'value': data['au14'],
                'description': '嘴角收紧，可能表示紧张或控制情绪'
            }
        
        # AU15 嘴角下拉
        if 'au15' in data and data['au15'] > 0.3:
            evidence['au15'] = {
                'value': data['au15'],
                'description': '嘴角下拉，可能表示负面情绪或不满'
            }
        
        # AU23 嘴唇紧抿
        if 'au23' in data and data['au23'] > 0.3:
            evidence['au23'] = {
                'value': data['au23'],
                'description': '嘴唇紧抿，可能表示紧张或试图控制情绪'
            }
        
        return evidence if evidence else None
    
    def analyze_audio_evidence(self, data: Dict) -> Dict:
        """分析语音证据"""
        evidence = {}
        
        # 音调变化异常
        if 'pitch_change' in data and abs(data['pitch_change']) > 50:
            evidence['pitch_change'] = {
                'value': f"{data['pitch_change']:+.1f} Hz",
                'description': '音调变化异常，可能表示情绪波动或紧张'
            }
        
        # 停顿频率异常
        if 'pause_count' in data and data['pause_count'] > 8:
            evidence['pause_frequency'] = {
                'value': f"{data['pause_count']} 次/分钟",
                'description': '停顿频率增加，可能表示思考或犹豫'
            }
        
        # 停顿时长异常
        if 'avg_pause_duration' in data and data['avg_pause_duration'] > 2.0:
            evidence['pause_duration'] = {
                'value': f"{data['avg_pause_duration']:.1f} 秒",
                'description': '停顿时长增加，可能表示思考或组织语言'
            }
        
        return evidence if evidence else None
    
    def calculate_severity(self, credibility: float, eye_abnormality: float, 
                          facial_abnormality: float, audio_abnormality: float) -> str:
        """计算可疑程度"""
        if credibility < 0.3 or (eye_abnormality + facial_abnormality + audio_abnormality) / 3 > 0.6:
            return "高度可疑"
        elif credibility < 0.5 or (eye_abnormality + facial_abnormality + audio_abnormality) / 3 > 0.4:
            return "可疑"
        else:
            return "轻微可疑"
    
    def get_confidence_level(self, credibility: float, 
                           data_quality: Dict) -> Tuple[float, str]:
        """
        计算判断的置信度
        
        置信度取决于：
        1. 数据质量（是否所有模态都有有效数据）
        2. 各模态之间的一致性
        3. 观察时长（更长的观察提供更可靠的判断）
        
        Args:
            credibility: 当前可信度评分
            data_quality: 数据质量指标
            
        Returns:
            Tuple[float, str]: (置信度0-1, 置信度描述)
        """
        confidence = 1.0
        
        # 1. 数据完整性
        available_modalities = 0
        total_modalities = 4
        
        if data_quality.get('has_eye_data', False):
            available_modalities += 1
        if data_quality.get('has_facial_data', False):
            available_modalities += 1
        if data_quality.get('has_audio_data', False):
            available_modalities += 1
        if data_quality.get('has_head_data', False):
            available_modalities += 1
        
        data_completeness = available_modalities / total_modalities
        confidence *= data_completeness
        
        # 2. 观察时长（前60秒逐渐建立置信度）
        observation_time = data_quality.get('observation_time', 0)
        time_factor = min(1.0, observation_time / 60.0)
        confidence *= time_factor
        
        # 3. 各模态一致性
        if len(self.credibility_history) >= 10:
            recent_scores = [item['score'] for item in list(self.credibility_history)[-10:]]
            score_std = np.std(recent_scores)
            # 标准差越小，一致性越高
            consistency_factor = max(0.5, 1.0 - score_std)
            confidence *= consistency_factor
        
        # 转换为描述
        if confidence >= 0.8:
            confidence_desc = '高置信度'
        elif confidence >= 0.5:
            confidence_desc = '中等置信度'
        else:
            confidence_desc = '低置信度（数据不足）'
        
        return confidence, confidence_desc
    
    def update_judgment(self, eye_metrics: Dict, facial_metrics: Dict, 
                       audio_metrics: Dict, body_metrics: Dict = None,
                       heart_metrics: Dict = None) -> Dict:
        """
        更新综合研判（支持心率分析）
        
        Args:
            eye_metrics: 眼部分析指标
            facial_metrics: 面部分析指标
            audio_metrics: 语音分析指标
            body_metrics: 肢体姿态分析指标（可选）
            heart_metrics: 心率分析指标（可选）
            
        Returns:
            Dict: 研判结果
        """
        current_time = time.time()
        
        # 提取异常评分
        eye_abnormality = eye_metrics.get('abnormality_score', 0)
        facial_abnormality = facial_metrics.get('abnormality_score', 0)
        audio_abnormality = audio_metrics.get('abnormality_score', 0)
        body_abnormality = 0  # 默认值
        
        # 添加肢体评分历史
        if body_metrics:
            body_abnormality = body_metrics.get('abnormality_score', 0)
            if not hasattr(self, 'body_score_history'):
                self.body_score_history = deque(maxlen=config.BUFFER_SIZE)
            self.body_score_history.append({
                'timestamp': current_time,
                'score': body_abnormality
            })
        
        # 记录各模态评分
        self.eye_score_history.append({
            'timestamp': current_time,
            'score': eye_abnormality
        })
        self.facial_score_history.append({
            'timestamp': current_time,
            'score': facial_abnormality
        })
        self.audio_score_history.append({
            'timestamp': current_time,
            'score': audio_abnormality
        })
        
        # 计算加权异常评分（包含心率）
        heart_abnormality = 0
        heart_confidence = 0
        if heart_metrics:
            heart_abnormality = heart_metrics.get('abnormality_score', 0)
            heart_confidence = heart_metrics.get('confidence', 0)
            if not hasattr(self, 'heart_score_history'):
                self.heart_score_history = deque(maxlen=config.BUFFER_SIZE)
            self.heart_score_history.append({
                'timestamp': current_time,
                'score': heart_abnormality
            })
        
        if body_metrics and heart_metrics and heart_confidence > 0.03:
            # 全部模态可用：眼部20%，面部25%，语音15%，肢体25%，心率15%
            weighted_abnormality = (
                eye_abnormality * 0.20 +
                facial_abnormality * 0.25 +
                audio_abnormality * 0.15 +
                body_abnormality * 0.25 +
                heart_abnormality * 0.15 * heart_confidence  # 根据置信度调整心率权重
            )
        elif body_metrics:
            # 有肢体数据但无心率
            adjusted_weights = {
                'eye': self.weights['eye_behavior'] * 0.8,
                'facial': self.weights['facial_expression'] * 0.8,
                'head': self.weights['head_movement'] * 0.8,
                'audio': self.weights['audio_features'] * 0.8,
                'body': 0.2  # 分配20%的权重给肢体分析
            }
            
            weighted_abnormality = (
                eye_abnormality * adjusted_weights['eye'] +
                facial_abnormality * adjusted_weights['facial'] +
                audio_abnormality * adjusted_weights['audio'] +
                body_abnormality * adjusted_weights['body']
            )
        else:
            # 使用原始权重
            weighted_abnormality = self.calculate_weighted_score(
                eye_abnormality, facial_abnormality, audio_abnormality
            )
        
        # 计算可信度评分
        credibility = self.calculate_credibility_score(weighted_abnormality)
        
        # 记录可信度历史
        self.credibility_history.append({
            'timestamp': current_time,
            'score': credibility
        })
        
        # 记录时间段分析数据
        # 提取动作单元
        action_units = facial_metrics.get('action_units', {})
        
        timeline_data = {
            'timestamp': current_time,
            'credibility': credibility,
            'eye_abnormality': eye_abnormality,
            'facial_abnormality': facial_abnormality,
            'audio_abnormality': audio_abnormality,
            'blink_rate': eye_metrics.get('blink_rate', 0),
            'gaze_direction': eye_metrics.get('gaze_direction', 'center'),
            'pupil_change_rate': eye_metrics.get('pupil_change_rate', 0),
            'au4': action_units.get('AU4', 0),
            'au12': action_units.get('AU12', 0),
            'au14': action_units.get('AU14', 0),
            'au15': action_units.get('AU15', 0),
            'au23': action_units.get('AU23', 0),
            'pitch_change': audio_metrics.get('pitch', {}).get('pitch_change', 0),
            'pause_count': audio_metrics.get('pause', {}).get('pause_count', 0),
            'avg_pause_duration': audio_metrics.get('pause', {}).get('avg_pause_duration', 0)
        }
        
        # 如果有body_metrics和heart_metrics，也添加进去
        if body_metrics:
            timeline_data['body_abnormality'] = body_metrics.get('abnormality_score', 0)
            timeline_data['hand_to_face'] = body_metrics.get('hand_to_face', 0)
            timeline_data['posture_change'] = body_metrics.get('posture_change', 0)
        
        if heart_metrics:
            timeline_data['heart_abnormality'] = heart_metrics.get('abnormality_score', 0)
            timeline_data['heart_rate'] = heart_metrics.get('heart_rate', 0)
        
        self.timeline_analysis.append(timeline_data)
        
        # 分析时间段（只添加新的可疑时间段）
        new_suspicious_periods = self.analyze_timeline(current_time)
        self.suspicious_periods.extend(new_suspicious_periods)
        
        # 记录新发现的时间段数量
        if new_suspicious_periods:
            print(f"[时间段分析] 发现{len(new_suspicious_periods)}个新的可疑时间段")
        
        # 获取研判结论
        judgment_label, judgment_desc = self.get_judgment_label(credibility)
        
        # 评估数据质量
        data_quality = {
            'has_eye_data': eye_abnormality > 0,
            'has_facial_data': facial_abnormality > 0,
            'has_audio_data': audio_abnormality > 0,
            'has_head_data': True,
            'observation_time': len(self.credibility_history) / config.FPS
        }
        
        # 计算置信度
        confidence, confidence_desc = self.get_confidence_level(credibility, data_quality)
        
        # 记录研判历史
        judgment_record = {
            'timestamp': current_time,
            'credibility': credibility,
            'label': judgment_label,
            'confidence': confidence
        }
        self.judgment_history.append(judgment_record)
        
        # 构建判断结果
        judgment_result = {
            'credibility_score': credibility,
            'judgment_label': judgment_label,
            'judgment_description': judgment_desc,
            'confidence': confidence,
            'confidence_description': confidence_desc,
            'weighted_abnormality': weighted_abnormality,
            'modality_scores': {
                'eye': 1.0 - eye_abnormality,
                'facial': 1.0 - facial_abnormality,
                'audio': 1.0 - audio_abnormality,
                'body': 1.0 - body_abnormality if body_metrics else 1.0,
                'heart': 1.0 - heart_abnormality if heart_metrics and heart_confidence > 0.03 else 1.0
            },
            'heart_rate_data': {
                'current_hr': heart_metrics.get('heart_rate', 0) if heart_metrics else 0,
                'avg_hr': heart_metrics.get('avg_heart_rate', 0) if heart_metrics else 0,
                'is_elevated': heart_metrics.get('is_elevated', False) if heart_metrics else False,
                'confidence': heart_confidence
            }
        }
        
        # 保存当前判断结果
        self.current_judgment = judgment_result
        
        return judgment_result
    
    def get_time_window_statistics(self, window_seconds: int = 30) -> Dict:
        """
        获取时间窗口内的统计数据
        
        Args:
            window_seconds: 时间窗口大小（秒）
            
        Returns:
            Dict: 统计数据
        """
        current_time = time.time()
        
        # 筛选窗口内的数据
        window_data = [item for item in self.credibility_history 
                      if current_time - item['timestamp'] <= window_seconds]
        
        if len(window_data) == 0:
            return {
                'mean_credibility': 1.0,
                'min_credibility': 1.0,
                'max_credibility': 1.0,
                'credibility_trend': 'stable'
            }
        
        scores = [item['score'] for item in window_data]
        
        # 计算趋势（线性拟合）
        if len(scores) >= 2:
            x = np.arange(len(scores))
            slope = np.polyfit(x, scores, 1)[0]
            
            if slope > 0.01:
                trend = 'improving'  # 可信度提升
            elif slope < -0.01:
                trend = 'declining'  # 可信度下降
            else:
                trend = 'stable'     # 稳定
        else:
            trend = 'stable'
        
        return {
            'mean_credibility': np.mean(scores),
            'min_credibility': np.min(scores),
            'max_credibility': np.max(scores),
            'std_credibility': np.std(scores),
            'credibility_trend': trend
        }
    
    def generate_detailed_report(self, eye_metrics: Dict, facial_metrics: Dict,
                                audio_metrics: Dict, current_judgment: Dict) -> str:
        """
        生成详细的分析报告
        
        Args:
            eye_metrics: 眼部指标
            facial_metrics: 面部指标
            audio_metrics: 语音指标
            current_judgment: 当前研判结果
            
        Returns:
            str: 详细报告文本
        """
        report_lines = []
        
        report_lines.append("=" * 60)
        report_lines.append("多模态撒谎研判分析报告")
        report_lines.append("=" * 60)
        report_lines.append("")
        
        # 研判结论
        report_lines.append(f"研判结论: {current_judgment['judgment_label']}")
        report_lines.append(f"可信度评分: {current_judgment['credibility_score']:.2%}")
        report_lines.append(f"置信度: {current_judgment['confidence_description']} "
                          f"({current_judgment['confidence']:.2%})")
        report_lines.append(f"说明: {current_judgment['judgment_description']}")
        report_lines.append("")
        
        # 各模态详细分析
        report_lines.append("-" * 60)
        report_lines.append("眼部行为分析:")
        report_lines.append(f"  眨眼频率: {eye_metrics.get('blink_rate', 0):.1f} 次/分钟 "
                          f"(正常范围: {config.EYE_BLINK_THRESHOLD['normal_min']}-"
                          f"{config.EYE_BLINK_THRESHOLD['normal_max']})")
        report_lines.append(f"  凝视方向: {eye_metrics.get('gaze_direction', 'center')}")
        report_lines.append(f"  异常评分: {eye_metrics.get('abnormality_score', 0):.2%}")
        report_lines.append("")
        
        report_lines.append("-" * 60)
        report_lines.append("面部表情分析:")
        au_values = facial_metrics.get('action_units', {})
        for au_name, value in au_values.items():
            if value > 0.3:  # 只显示显著激活的AU
                report_lines.append(f"  {au_name}: {value:.2f}")
        
        head_freq = facial_metrics.get('head_movement', {})
        report_lines.append(f"  点头频率: {head_freq.get('nod_frequency', 0)} 次/分钟")
        report_lines.append(f"  摇头频率: {head_freq.get('shake_frequency', 0)} 次/分钟")
        report_lines.append(f"  异常评分: {facial_metrics.get('abnormality_score', 0):.2%}")
        report_lines.append("")
        
        report_lines.append("-" * 60)
        report_lines.append("语音特征分析:")
        pitch_data = audio_metrics.get('pitch', {})
        pause_data = audio_metrics.get('pause', {})
        report_lines.append(f"  当前音调: {pitch_data.get('current_pitch', 0):.1f} Hz")
        report_lines.append(f"  音调变化: {pitch_data.get('pitch_change', 0):+.1f} Hz")
        report_lines.append(f"  停顿次数: {pause_data.get('pause_count', 0)} 次/分钟")
        report_lines.append(f"  平均停顿: {pause_data.get('avg_pause_duration', 0):.2f} 秒")
        report_lines.append(f"  异常评分: {audio_metrics.get('abnormality_score', 0):.2%}")
        report_lines.append("")
        
        # 学术参考
        report_lines.append("-" * 60)
        report_lines.append("学术依据:")
        report_lines.append("1. Ekman, P. & Friesen, W. V. (1978). Facial Action Coding System.")
        report_lines.append("2. Porter, S. & Ten Brinke, L. (2008). Reading between the lies.")
        report_lines.append("3. Vrij, A. (2008). Detecting lies and deceit.")
        report_lines.append("4. DePaulo, B. M., et al. (2003). Cues to deception.")
        report_lines.append("")
        
        report_lines.append("注意: 本系统仅供辅助参考，不应作为唯一判断依据。")
        report_lines.append("=" * 60)
        
        return "\n".join(report_lines)
    
    def get_current_judgment(self) -> Dict:
        """
        获取当前研判结果
        
        Returns:
            Dict: 当前研判结果，如果没有则返回None
        """
        return self.current_judgment
        
    def get_timeline_analysis(self) -> Dict:
        """
        获取时间段分析结果
        
        Returns:
            Dict: 时间段分析结果
        """
        # 按严重程度和可信度排序可疑时间段
        sorted_periods = self.sort_suspicious_periods_by_severity()
        
        return {
            'suspicious_periods': sorted_periods,
            'total_periods': len(self.suspicious_periods),
            'high_severity_periods': [p for p in sorted_periods if p['severity'] == '高度可疑'],
            'medium_severity_periods': [p for p in sorted_periods if p['severity'] == '可疑'],
            'low_severity_periods': [p for p in sorted_periods if p['severity'] == '轻微可疑']
        }
    
    def sort_suspicious_periods_by_severity(self) -> List[Dict]:
        """
        按严重程度排序可疑时间段
        
        排序规则：
        1. 高度可疑 > 可疑 > 轻微可疑
        2. 相同严重程度内，按可信度评分升序（越低越可疑）
        3. 相同可信度内，按异常评分降序（越高越可疑）
        
        Returns:
            List[Dict]: 排序后的可疑时间段列表
        """
        def severity_score(period):
            """计算严重程度分数，分数越低越严重"""
            severity_weights = {
                '高度可疑': 1,
                '可疑': 2,
                '轻微可疑': 3
            }
            
            # 基础严重程度分数
            base_score = severity_weights.get(period['severity'], 3)
            
            # 可信度分数（越低越可疑）
            credibility_score = period['credibility']
            
            # 异常评分分数（越高越可疑）
            abnormality_score = (period['eye_abnormality'] + 
                               period['facial_abnormality'] + 
                               period['audio_abnormality']) / 3
            
            # 综合分数：基础分数 + 可信度分数 - 异常评分分数
            # 分数越低表示越可疑
            total_score = base_score + credibility_score - abnormality_score
            
            return total_score
        
        # 按严重程度分数排序（升序）
        sorted_periods = sorted(self.suspicious_periods, key=severity_score)
        
        return sorted_periods
    
    def reset(self):
        """重置模型状态"""
        self.credibility_history.clear()
        self.eye_score_history.clear()
        self.facial_score_history.clear()
        self.audio_score_history.clear()
        self.judgment_history.clear()
        self.timeline_analysis.clear()
        self.suspicious_periods.clear()
        self.evidence_timeline.clear()
        
        # 重置肢体评分历史（如果存在）
        if hasattr(self, 'body_score_history'):
            self.body_score_history.clear()
            
        self.baseline_credibility = 1.0
        self.current_judgment = None

