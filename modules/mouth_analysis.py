import numpy as np
import time
from collections import deque

class MouthAnalysis:
    def __init__(self):
        # 嘴部关键点索引 (MediaPipe FaceMesh)
        self.MOUTH_INDICES = [
            61, 185, 40, 39, 37, 0, 267, 269, 270, 409,
            291, 375, 321, 405, 314, 17, 84, 181, 91, 146,
            61, 78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308
        ]
        
        # 嘴角关键点
        self.LEFT_CORNER = 61
        self.RIGHT_CORNER = 291
        
        # 上下嘴唇关键点
        self.UPPER_LIP = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291]
        self.LOWER_LIP = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291]
        
        # 嘴部动作历史
        self.mouth_aspect_ratio_history = deque(maxlen=90)  # 3秒的MAR历史 (30fps)
        self.lip_tightness_history = deque(maxlen=90)
        self.asymmetry_history = deque(maxlen=90)
        
        # 动作计数
        self.lip_purse_count = 0  # 嘴唇紧抿次数 (AU23/AU24)
        self.corner_depress_count = 0  # 嘴角下拉次数 (AU15)
        self.asymmetric_smile_count = 0  # 不对称笑容次数 (AU12不对称)
        self.lip_lick_count = 0  # 舔唇次数
        
        # 上次更新时间
        self.last_update_time = time.time()
    
    def calculate_mouth_aspect_ratio(self, mouth_landmarks):
        """计算嘴部纵横比 (Mouth Aspect Ratio)"""
        # 提取垂直关键点
        upper_lip_center = np.mean([mouth_landmarks[i] for i in [37, 0, 267]], axis=0)
        lower_lip_center = np.mean([mouth_landmarks[i] for i in [84, 17, 314]], axis=0)
        
        # 提取水平关键点
        left_corner = mouth_landmarks[self.LEFT_CORNER]
        right_corner = mouth_landmarks[self.RIGHT_CORNER]
        
        # 计算垂直和水平距离
        vertical_dist = np.linalg.norm(upper_lip_center - lower_lip_center)
        horizontal_dist = np.linalg.norm(left_corner - right_corner)
        
        # 计算MAR
        mar = vertical_dist / horizontal_dist if horizontal_dist > 0 else 0
        
        return mar
    
    def calculate_lip_tightness(self, mouth_landmarks):
        """计算嘴唇紧张度"""
        # 计算上下嘴唇的平均厚度
        upper_lip_outer = np.mean([mouth_landmarks[i] for i in self.UPPER_LIP], axis=0)
        upper_lip_inner = np.mean([mouth_landmarks[i] for i in [78, 95, 88, 178, 87]], axis=0)
        
        lower_lip_outer = np.mean([mouth_landmarks[i] for i in self.LOWER_LIP], axis=0)
        lower_lip_inner = np.mean([mouth_landmarks[i] for i in [14, 317, 402, 318, 324]], axis=0)
        
        # 计算嘴唇厚度
        upper_thickness = np.linalg.norm(upper_lip_outer - upper_lip_inner)
        lower_thickness = np.linalg.norm(lower_lip_outer - lower_lip_inner)
        
        # 嘴唇紧张度 (厚度的倒数)
        tightness = 1.0 / (upper_thickness + lower_thickness) if (upper_thickness + lower_thickness) > 0 else 0
        
        return tightness
    
    def calculate_mouth_asymmetry(self, mouth_landmarks):
        """计算嘴部不对称性"""
        # 提取嘴角和中心点
        left_corner = mouth_landmarks[self.LEFT_CORNER]
        right_corner = mouth_landmarks[self.RIGHT_CORNER]
        center = mouth_landmarks[0]  # 嘴部中心
        
        # 计算左右嘴角到中心的距离
        left_dist = np.linalg.norm(left_corner - center)
        right_dist = np.linalg.norm(right_corner - center)
        
        # 计算不对称指数 (0表示完全对称)
        asymmetry = abs(left_dist - right_dist) / max(left_dist, right_dist) if max(left_dist, right_dist) > 0 else 0
        
        return asymmetry
    
    def detect_action_units(self, mar, tightness, asymmetry):
        """检测面部动作单元 (Action Units)"""
        # 阈值
        MAR_THRESHOLD = 0.5  # 张嘴阈值
        TIGHTNESS_THRESHOLD = 2.0  # 紧抿阈值
        ASYMMETRY_THRESHOLD = 0.2  # 不对称阈值
        
        # 检测嘴唇紧抿 (AU23/AU24)
        lip_purse = tightness > TIGHTNESS_THRESHOLD
        
        # 检测嘴角下拉 (AU15) - 通过MAR和不对称性共同判断
        corner_depress = mar < 0.2 and asymmetry > 0.1
        
        # 检测不对称笑容 (AU12不对称)
        asymmetric_smile = mar > 0.3 and asymmetry > ASYMMETRY_THRESHOLD
        
        # 检测舔唇动作 (通过MAR的快速变化)
        lip_lick = False
        if len(self.mouth_aspect_ratio_history) > 5:
            mar_changes = [abs(self.mouth_aspect_ratio_history[i] - self.mouth_aspect_ratio_history[i-1]) 
                          for i in range(1, len(self.mouth_aspect_ratio_history))]
            if max(mar_changes[-5:]) > 0.15:  # 最近5帧内有明显变化
                lip_lick = True
        
        return lip_purse, corner_depress, asymmetric_smile, lip_lick
    
    def analyze(self, face_landmarks):
        """分析嘴部数据"""
        if face_landmarks is None:
            # 返回默认值
            return {
                "mouth_aspect_ratio": 0.3,
                "lip_tightness": 1.0,
                "mouth_asymmetry": 0,
                "lip_purse_frequency": 0,
                "corner_depress_frequency": 0,
                "asymmetric_smile_frequency": 0,
                "lip_lick_frequency": 0,
                "mar_values": [0.3] * 30,  # 默认MAR值
                "tightness_values": [1.0] * 30,  # 默认紧张度值
                "asymmetry_values": [0] * 30,  # 默认不对称值
                "is_suspicious": False
            }
        
        # 提取嘴部关键点
        mouth_landmarks = {}
        for idx in self.MOUTH_INDICES:
            mouth_landmarks[idx] = np.array([
                face_landmarks.landmark[idx].x,
                face_landmarks.landmark[idx].y,
                face_landmarks.landmark[idx].z
            ])
        
        # 计算嘴部指标
        mar = self.calculate_mouth_aspect_ratio(mouth_landmarks)
        tightness = self.calculate_lip_tightness(mouth_landmarks)
        asymmetry = self.calculate_mouth_asymmetry(mouth_landmarks)
        
        # 更新历史记录
        self.mouth_aspect_ratio_history.append(mar)
        self.lip_tightness_history.append(tightness)
        self.asymmetry_history.append(asymmetry)
        
        # 检测动作单元
        lip_purse, corner_depress, asymmetric_smile, lip_lick = self.detect_action_units(mar, tightness, asymmetry)
        
        # 更新动作计数
        current_time = time.time()
        time_diff = current_time - self.last_update_time
        self.last_update_time = current_time
        
        if lip_purse:
            self.lip_purse_count += 1
        
        if corner_depress:
            self.corner_depress_count += 1
        
        if asymmetric_smile:
            self.asymmetric_smile_count += 1
        
        if lip_lick:
            self.lip_lick_count += 1
        
        # 计算频率 (次/分钟)
        time_window = 60  # 1分钟
        lip_purse_frequency = (self.lip_purse_count / time_window) * 60 if time_window > 0 else 0
        corner_depress_frequency = (self.corner_depress_count / time_window) * 60 if time_window > 0 else 0
        asymmetric_smile_frequency = (self.asymmetric_smile_count / time_window) * 60 if time_window > 0 else 0
        lip_lick_frequency = (self.lip_lick_count / time_window) * 60 if time_window > 0 else 0
        
        # 每分钟重置计数
        if current_time % 60 < time_diff:
            self.lip_purse_count = 0
            self.corner_depress_count = 0
            self.asymmetric_smile_count = 0
            self.lip_lick_count = 0
        
        # 可疑性评估
        is_suspicious = False
        
        # 频繁嘴唇紧抿
        if lip_purse_frequency > 10:
            is_suspicious = True
        
        # 频繁嘴角下拉
        if corner_depress_frequency > 5:
            is_suspicious = True
        
        # 高度不对称笑容
        if asymmetric_smile_frequency > 3 and max(list(self.asymmetry_history)) > 0.3:
            is_suspicious = True
        
        # 频繁舔唇
        if lip_lick_frequency > 8:
            is_suspicious = True
        
        return {
            "mouth_aspect_ratio": float(mar),
            "lip_tightness": float(tightness),
            "mouth_asymmetry": float(asymmetry),
            "lip_purse_frequency": float(lip_purse_frequency),
            "corner_depress_frequency": float(corner_depress_frequency),
            "asymmetric_smile_frequency": float(asymmetric_smile_frequency),
            "lip_lick_frequency": float(lip_lick_frequency),
            "mar_values": [float(m) for m in list(self.mouth_aspect_ratio_history)],
            "tightness_values": [float(t) for t in list(self.lip_tightness_history)],
            "asymmetry_values": [float(a) for a in list(self.asymmetry_history)],
            "is_suspicious": is_suspicious
        }
