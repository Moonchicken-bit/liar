"""
眼部行为分析模块 - 修复版
分析眨眼频率、瞳孔变化和凝视方向
"""

import numpy as np
from collections import deque
import time
from typing import Dict, List, Tuple
import config
import cv2
import mediapipe as mp


class EyeAnalyzer:
    """眼部行为分析器 - 实时分析眨眼、瞳孔和凝视行为"""
    
    def __init__(self):
        """初始化眼部分析器"""
        # 初始化MediaPipe Face Mesh
        self.face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        self.face_mesh_solution = self.face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,  # 必须启用！眼部分析需要虹膜数据
            min_detection_confidence=0.5,  # 降低以提高检测速度
            min_tracking_confidence=0.5   # 降低以提高跟踪速度
        )
        
        # 眨眼检测
        self.blink_history = deque(maxlen=config.BUFFER_SIZE)
        self.blink_timestamps = deque(maxlen=100)
        self.last_eye_state = 'open'
        self.blink_counter = 0
        self.blink_start_time = None  # 记录眨眼开始时间
        
        # 瞳孔追踪
        self.pupil_diameter_history = deque(maxlen=config.BUFFER_SIZE)
        self.baseline_pupil_diameter = None
        
        # 凝视方向追踪
        self.gaze_direction_history = deque(maxlen=config.BUFFER_SIZE)
        self.gaze_event_timestamps = {
            'left_up': deque(maxlen=50),
            'right_up': deque(maxlen=50),
            'left_down': deque(maxlen=50),
            'right_down': deque(maxlen=50),
            'up': deque(maxlen=50),
            'down': deque(maxlen=50),
            'left': deque(maxlen=50),
            'right': deque(maxlen=50),
            'center': deque(maxlen=50)
        }
        
        # MediaPipe眼部和虹膜索引
        self.LEFT_EYE_INDICES = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE_INDICES = [362, 385, 387, 263, 373, 380]
        self.LEFT_IRIS_INDICES = [468, 469, 470, 471, 472]
        self.RIGHT_IRIS_INDICES = [473, 474, 475, 476, 477]
        
        # 时间追踪
        self.start_time = time.time()
        self.last_update_time = time.time()
        
    def calculate_eye_aspect_ratio(self, eye_landmarks: np.ndarray) -> float:
        """计算眼睛纵横比 (EAR)"""
        if len(eye_landmarks) < 6:
            return 0.0
            
        # 计算垂直距离
        vertical_1 = np.linalg.norm(eye_landmarks[1] - eye_landmarks[5])
        vertical_2 = np.linalg.norm(eye_landmarks[2] - eye_landmarks[4])
        
        # 计算水平距离
        horizontal = np.linalg.norm(eye_landmarks[0] - eye_landmarks[3])
        
        if horizontal == 0:
            return 0.0
        
        ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
        return ear
    
    def detect_blink(self, left_eye: np.ndarray, right_eye: np.ndarray) -> bool:
        """检测眨眼动作 - 超灵敏版"""
        left_ear = self.calculate_eye_aspect_ratio(left_eye)
        right_ear = self.calculate_eye_aspect_ratio(right_eye)
        
        avg_ear = (left_ear + right_ear) / 2.0
        
        # 进一步降低阈值提高灵敏度（从0.19降到0.17）
        # 研究表明正常眨眼时EAR会降到0.15-0.20之间
        # 使用更低的阈值可以捕捉到更细微的眨眼
        EAR_THRESHOLD = 0.17  # 超灵敏的眨眼检测
        HYSTERESIS = 0.015  # 减小滞后阈值，提高响应速度
        
        current_time = time.time()
        blink_detected = False
        
        # 检测眨眼（状态从开到闭再到开，使用滞后避免误检测）
        if avg_ear < (EAR_THRESHOLD - HYSTERESIS) and self.last_eye_state == 'open':
            self.last_eye_state = 'closed'
            self.blink_start_time = current_time
        elif avg_ear >= (EAR_THRESHOLD + HYSTERESIS) and self.last_eye_state == 'closed':
            self.last_eye_state = 'open'
            # 检查眨眼持续时间（避免误检测）
            if hasattr(self, 'blink_start_time'):
                blink_duration = current_time - self.blink_start_time
                # 正常眨眼持续0.1-0.4秒
                if 0.05 < blink_duration < 0.5:
                    self.blink_counter += 1
                    self.blink_timestamps.append(current_time)
                    blink_detected = True
                    print(f"[眨眼检测] 检测到眨眼 #{self.blink_counter}, EAR={avg_ear:.3f}, 持续{blink_duration:.3f}秒")
        
        # 记录眨眼历史
        self.blink_history.append({
            'timestamp': current_time,
            'ear': avg_ear,
            'blink': blink_detected
        })
        
        return blink_detected
    
    def calculate_blink_rate(self) -> float:
        """计算眨眼频率（每分钟眨眼次数）"""
        current_time = time.time()
        
        # 只统计最近60秒内的眨眼
        recent_blinks = [t for t in self.blink_timestamps 
                        if current_time - t <= 60]
        
        if len(recent_blinks) == 0:
            return 0.0
        
        # 计算时间跨度
        time_span = current_time - min(recent_blinks)
        
        if time_span < 1.0:  # 至少1秒
            return float(len(recent_blinks))
        
        # 转换为每分钟次数
        blink_rate = len(recent_blinks) / time_span * 60.0
        
        return blink_rate
    
    def estimate_pupil_diameter(self, iris_landmarks: np.ndarray) -> float:
        """估算瞳孔直径"""
        if len(iris_landmarks) < 5:
            return 0.0
        
        # 使用虹膜中心和边缘点估算直径
        center = iris_landmarks[0]
        edge_points = iris_landmarks[1:]
        
        # 计算平均距离作为半径
        distances = [np.linalg.norm(center - point) for point in edge_points]
        avg_radius = np.mean(distances)
        
        diameter = avg_radius * 2
        
        return diameter
    
    def detect_gaze_direction(self, face_landmarks_3d: np.ndarray, 
                            left_iris: np.ndarray, right_iris: np.ndarray) -> str:
        """检测凝视方向"""
        if len(left_iris) == 0 or len(right_iris) == 0:
            return 'center'
        
        # 获取虹膜中心
        left_iris_center = left_iris[0]
        right_iris_center = right_iris[0]
        
        # 计算虹膜中心的平均位置
        iris_x = (left_iris_center[0] + right_iris_center[0]) / 2.0
        iris_y = (left_iris_center[1] + right_iris_center[1]) / 2.0
        
        # 面部中心参考点（鼻尖）
        nose_tip = face_landmarks_3d[1]
        
        # 计算相对位置
        delta_x = iris_x - nose_tip[0]
        delta_y = iris_y - nose_tip[1]
        
        # 降低阈值提高灵敏度
        HORIZONTAL_THRESHOLD = 0.015
        VERTICAL_THRESHOLD = 0.015
        
        # 判断方向
        direction = 'center'
        
        if delta_y < -VERTICAL_THRESHOLD:
            if delta_x < -HORIZONTAL_THRESHOLD:
                direction = 'left_up'
            elif delta_x > HORIZONTAL_THRESHOLD:
                direction = 'right_up'
            else:
                direction = 'up'
        elif delta_y > VERTICAL_THRESHOLD:
            if delta_x < -HORIZONTAL_THRESHOLD:
                direction = 'left_down'
            elif delta_x > HORIZONTAL_THRESHOLD:
                direction = 'right_down'
            else:
                direction = 'down'
        else:
            if delta_x < -HORIZONTAL_THRESHOLD:
                direction = 'left'
            elif delta_x > HORIZONTAL_THRESHOLD:
                direction = 'right'
        
        # 记录事件
        current_time = time.time()
        if direction in self.gaze_event_timestamps:
            self.gaze_event_timestamps[direction].append(current_time)
        
        self.gaze_direction_history.append({
            'timestamp': current_time,
            'direction': direction
        })
        
        return direction
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """处理单帧图像并分析眼部行为"""
        try:
            # 转换为RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # MediaPipe处理
            results = self.face_mesh_solution.process(rgb_frame)
            
            if results.multi_face_landmarks:
                face_landmarks = results.multi_face_landmarks[0]
                
                # 提取3D坐标
                landmarks_3d = np.array([[lm.x, lm.y, lm.z] 
                                        for lm in face_landmarks.landmark])
                
                # 提取眼部和虹膜标记点
                left_eye = landmarks_3d[self.LEFT_EYE_INDICES]
                right_eye = landmarks_3d[self.RIGHT_EYE_INDICES]
                left_iris = landmarks_3d[self.LEFT_IRIS_INDICES]
                right_iris = landmarks_3d[self.RIGHT_IRIS_INDICES]
                
                # 检测眨眼
                self.detect_blink(left_eye, right_eye)
                
                # 分析瞳孔
                left_diameter = self.estimate_pupil_diameter(left_iris)
                right_diameter = self.estimate_pupil_diameter(right_iris)
                avg_diameter = (left_diameter + right_diameter) / 2.0
                
                # 初始化基线
                if self.baseline_pupil_diameter is None and avg_diameter > 0:
                    self.baseline_pupil_diameter = avg_diameter
                
                # 记录瞳孔历史
                self.pupil_diameter_history.append({
                    'timestamp': time.time(),
                    'diameter': avg_diameter
                })
                
                # 检测凝视方向
                gaze_direction = self.detect_gaze_direction(
                    landmarks_3d, left_iris, right_iris
                )
                
                # 在画面上绘制眼部标记（可选）
                # self.mp_drawing.draw_landmarks(...)
            
            return frame, self.get_current_metrics()
            
        except Exception as e:
            print(f"眼部分析错误: {e}")
            import traceback
            traceback.print_exc()
            return frame, self.get_current_metrics()
    
    def get_current_metrics(self) -> Dict:
        """获取当前眼部分析指标"""
        # 计算眨眼频率
        blink_rate = self.calculate_blink_rate()
        
        # 获取最新凝视方向
        gaze_direction = 'center'
        if len(self.gaze_direction_history) > 0:
            gaze_direction = self.gaze_direction_history[-1]['direction']
        
        # 计算瞳孔直径和变化率
        pupil_diameter = 4.5
        pupil_change = 0.0
        if len(self.pupil_diameter_history) > 0:
            latest = self.pupil_diameter_history[-1]
            pupil_diameter = latest['diameter']
            
            if self.baseline_pupil_diameter and self.baseline_pupil_diameter > 0:
                pupil_change = ((pupil_diameter - self.baseline_pupil_diameter) / 
                               self.baseline_pupil_diameter * 100.0)
        
        # 计算凝视中心比例
        gaze_center_ratio = 0.7
        if len(self.gaze_direction_history) > 0:
            recent = list(self.gaze_direction_history)[-30:]
            center_count = sum(1 for g in recent if g['direction'] == 'center')
            gaze_center_ratio = center_count / len(recent) if len(recent) > 0 else 0.7
        
        # 计算凝视变化次数
        gaze_changes = 0
        if len(self.gaze_direction_history) > 1:
            recent = list(self.gaze_direction_history)[-60:]
            for i in range(1, len(recent)):
                if recent[i]['direction'] != recent[i-1]['direction']:
                    gaze_changes += 1
        
        # 计算异常评分
        abnormality_score = self.calculate_eye_abnormality(
            blink_rate, gaze_direction, pupil_diameter
        )
        
        return {
            'blink_rate': blink_rate,
            'blink_count': self.blink_counter,
            'gaze_direction': gaze_direction,
            'pupil_diameter': pupil_diameter,
            'pupil_change': pupil_change,
            'gaze_center_ratio': gaze_center_ratio,
            'gaze_changes': gaze_changes,
            'abnormality_score': abnormality_score
        }
    
    def calculate_eye_abnormality(self, blink_rate, gaze_direction, pupil_diameter) -> float:
        """计算眼部异常度"""
        abnormality = 0.0
        
        # 眨眼频率异常（正常10-20次/分钟）
        if blink_rate < 5:
            abnormality += 0.3
        elif blink_rate > 30:
            abnormality += 0.3
        elif blink_rate < 10 or blink_rate > 25:
            abnormality += 0.15
        
        # 凝视方向异常（频繁上视可能是在回忆/构造）
        if gaze_direction in ['left_up', 'right_up', 'up']:
            abnormality += 0.1
        
        # 瞳孔直径异常
        if pupil_diameter > 0:
            if pupil_diameter < 3.0 or pupil_diameter > 7.0:
                abnormality += 0.2
        
        return min(abnormality, 1.0)
    
    def reset(self):
        """重置分析器"""
        self.blink_history.clear()
        self.blink_timestamps.clear()
        self.last_eye_state = 'open'
        self.blink_counter = 0
        self.pupil_diameter_history.clear()
        self.baseline_pupil_diameter = None
        self.gaze_direction_history.clear()
        for direction in self.gaze_event_timestamps:
            self.gaze_event_timestamps[direction].clear()
        self.start_time = time.time()
        self.last_update_time = time.time()

