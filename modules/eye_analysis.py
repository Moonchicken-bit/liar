import numpy as np
import time
from collections import deque

class EyeAnalysis:
    def __init__(self):
        # 眼睛关键点索引 (MediaPipe FaceMesh)
        # 左眼
        self.LEFT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        # 右眼
        self.RIGHT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        
        # 瞳孔关键点
        self.LEFT_IRIS_INDICES = [468, 469, 470, 471, 472]
        self.RIGHT_IRIS_INDICES = [473, 474, 475, 476, 477]
        
        # 眨眼历史记录
        self.blink_history = deque(maxlen=100)  # 存储最近100次眨眼
        self.blink_times = deque(maxlen=30)  # 存储最近30秒的眨眼时间
        self.eye_aspect_ratio_history = deque(maxlen=90)  # 3秒的EAR历史 (30fps)
        
        # 眼神追踪
        self.gaze_points = deque(maxlen=300)  # 10秒的注视点历史
        self.pupil_size_history = deque(maxlen=90)  # 3秒的瞳孔大小历史
        
        # 基线值
        self.baseline_blink_rate = 15  # 正常人每分钟眨眼次数约15-20次
        self.baseline_established = False
        
        # 上次眨眼时间
        self.last_blink_time = time.time()
        self.is_blinking = False
        
        # 初始化时间
        self.start_time = time.time()
    
    def calculate_ear(self, eye_landmarks):
        """计算眼睛纵横比 (Eye Aspect Ratio)"""
        # 垂直眼睛关键点
        v1 = np.linalg.norm(eye_landmarks[1] - eye_landmarks[5])
        v2 = np.linalg.norm(eye_landmarks[2] - eye_landmarks[4])
        
        # 水平眼睛关键点
        h = np.linalg.norm(eye_landmarks[0] - eye_landmarks[3])
        
        # 计算EAR
        ear = (v1 + v2) / (2.0 * h)
        return ear
    
    def detect_blink(self, ear):
        """检测眨眼"""
        # EAR阈值
        EAR_THRESHOLD = 0.2
        
        current_time = time.time()
        
        if not self.is_blinking and ear < EAR_THRESHOLD:
            self.is_blinking = True
            blink_start_time = current_time
            return False
        
        elif self.is_blinking and ear >= EAR_THRESHOLD:
            self.is_blinking = False
            blink_duration = current_time - self.last_blink_time
            self.last_blink_time = current_time
            self.blink_history.append(blink_duration)
            self.blink_times.append(current_time)
            return True
        
        return False
    
    def calculate_blink_rate(self):
        """计算眨眼频率 (次/分钟)"""
        current_time = time.time()
        # 计算过去一分钟内的眨眼次数
        one_minute_ago = current_time - 60
        recent_blinks = [t for t in self.blink_times if t > one_minute_ago]
        
        return len(recent_blinks)
    
    def calculate_blink_interval_std(self):
        """计算眨眼间隔标准差"""
        if len(self.blink_times) < 2:
            return 0
            
        intervals = []
        for i in range(1, len(self.blink_times)):
            intervals.append(self.blink_times[i] - self.blink_times[i-1])
        
        return np.std(intervals) if intervals else 0
    
    def calculate_blink_duration_avg(self):
        """计算平均眨眼持续时间"""
        return np.mean(list(self.blink_history)) if self.blink_history else 0
    
    def calculate_baseline_deviation(self, blink_rate):
        """计算与基线值的偏差百分比"""
        if self.baseline_established:
            return ((blink_rate - self.baseline_blink_rate) / self.baseline_blink_rate) * 100
        else:
            # 如果系统运行超过30秒，建立基线
            if time.time() - self.start_time > 30:
                self.baseline_blink_rate = max(1, blink_rate)  # 避免除以零
                self.baseline_established = True
            return 0
    
    def analyze_gaze(self, face_landmarks, iris_landmarks):
        """分析注视模式"""
        # 提取瞳孔中心
        iris_center = np.mean(iris_landmarks, axis=0)
        
        # 提取眼睛中心
        eye_center = np.mean(face_landmarks, axis=0)
        
        # 计算瞳孔偏移
        gaze_offset = iris_center - eye_center
        
        # 归一化偏移
        normalized_offset = gaze_offset / np.linalg.norm(gaze_offset) if np.linalg.norm(gaze_offset) > 0 else gaze_offset
        
        # 添加到注视历史
        self.gaze_points.append(normalized_offset)
        
        # 计算瞳孔大小 (使用凸包面积)
        from scipy.spatial import ConvexHull
        try:
            hull = ConvexHull(iris_landmarks)
            pupil_size = hull.volume
        except:
            pupil_size = 0
        
        self.pupil_size_history.append(pupil_size)
        
        # 计算注视稳定性 (注视点的标准差)
        gaze_stability = np.std([np.linalg.norm(p) for p in self.gaze_points]) if self.gaze_points else 0
        
        # 计算瞳孔大小变化
        pupil_change = np.std(list(self.pupil_size_history)) if len(self.pupil_size_history) > 1 else 0
        
        # 计算视线偏离频率 (视线方向变化超过阈值的次数)
        direction_changes = 0
        if len(self.gaze_points) > 10:
            for i in range(1, len(self.gaze_points)):
                if np.linalg.norm(self.gaze_points[i] - self.gaze_points[i-1]) > 0.2:
                    direction_changes += 1
        
        gaze_deviation_freq = direction_changes / max(1, len(self.gaze_points) - 1)
        
        return {
            "gaze_stability": float(gaze_stability),
            "pupil_change": float(pupil_change),
            "gaze_deviation_freq": float(gaze_deviation_freq),
            "current_gaze": normalized_offset.tolist()
        }
    
    def analyze(self, face_landmarks):
        """分析眼部数据"""
        if face_landmarks is None:
            # 返回默认值
            return {
                "blink_rate": 0,
                "blink_interval_std": 0,
                "blink_duration_avg": 0,
                "baseline_deviation": 0,
                "gaze_stability": 0,
                "pupil_change": 0,
                "gaze_deviation_freq": 0,
                "current_gaze": [0, 0, 0],
                "ear_values": [0.3] * 30,  # 默认EAR值
                "is_suspicious": False
            }
        
        # 提取左右眼关键点
        left_eye = np.array([(face_landmarks.landmark[idx].x, 
                             face_landmarks.landmark[idx].y, 
                             face_landmarks.landmark[idx].z) for idx in self.LEFT_EYE_INDICES])
        
        right_eye = np.array([(face_landmarks.landmark[idx].x, 
                              face_landmarks.landmark[idx].y, 
                              face_landmarks.landmark[idx].z) for idx in self.RIGHT_EYE_INDICES])
        
        # 提取虹膜关键点
        left_iris = np.array([(face_landmarks.landmark[idx].x, 
                              face_landmarks.landmark[idx].y, 
                              face_landmarks.landmark[idx].z) for idx in self.LEFT_IRIS_INDICES])
        
        right_iris = np.array([(face_landmarks.landmark[idx].x, 
                               face_landmarks.landmark[idx].y, 
                               face_landmarks.landmark[idx].z) for idx in self.RIGHT_IRIS_INDICES])
        
        # 计算EAR
        left_ear = self.calculate_ear(left_eye)
        right_ear = self.calculate_ear(right_eye)
        avg_ear = (left_ear + right_ear) / 2.0
        
        # 检测眨眼
        blink_detected = self.detect_blink(avg_ear)
        
        # 更新EAR历史
        self.eye_aspect_ratio_history.append(avg_ear)
        
        # 分析注视
        left_gaze = self.analyze_gaze(left_eye, left_iris)
        right_gaze = self.analyze_gaze(right_eye, right_iris)
        
        # 组合左右眼数据
        gaze_stability = (left_gaze["gaze_stability"] + right_gaze["gaze_stability"]) / 2
        pupil_change = (left_gaze["pupil_change"] + right_gaze["pupil_change"]) / 2
        gaze_deviation_freq = (left_gaze["gaze_deviation_freq"] + right_gaze["gaze_deviation_freq"]) / 2
        current_gaze = [(left_gaze["current_gaze"][i] + right_gaze["current_gaze"][i]) / 2 for i in range(3)]
        
        # 计算眨眼相关指标
        blink_rate = self.calculate_blink_rate()
        blink_interval_std = self.calculate_blink_interval_std()
        blink_duration_avg = self.calculate_blink_duration_avg()
        baseline_deviation = self.calculate_baseline_deviation(blink_rate)
        
        # 可疑性评估
        is_suspicious = False
        
        # 眨眼频率异常
        if abs(baseline_deviation) > 40:  # 偏离基线40%以上
            is_suspicious = True
        
        # 注视不稳定
        if gaze_stability > 0.3:
            is_suspicious = True
        
        # 瞳孔变化异常
        if pupil_change > 0.2:
            is_suspicious = True
        
        return {
            "blink_rate": float(blink_rate),
            "blink_interval_std": float(blink_interval_std),
            "blink_duration_avg": float(blink_duration_avg),
            "baseline_deviation": float(baseline_deviation),
            "gaze_stability": float(gaze_stability),
            "pupil_change": float(pupil_change),
            "gaze_deviation_freq": float(gaze_deviation_freq),
            "current_gaze": current_gaze,
            "ear_values": [float(ear) for ear in list(self.eye_aspect_ratio_history)],
            "is_suspicious": is_suspicious
        }
