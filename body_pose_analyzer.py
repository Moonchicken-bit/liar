#!/usr/bin/env python3
"""
上半身姿态分析模块 - 修复版
使用MediaPipe Pose实现肢体动作识别和分析
"""

import cv2
import numpy as np
import mediapipe as mp
import time
from collections import deque
import math
from typing import Dict, List, Tuple, Optional
import config

# 初始化MediaPipe Pose
mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils
mp_drawing_styles = mp.solutions.drawing_styles


class BodyPoseAnalyzer:
    """上半身姿态分析器 - 修复版"""
    
    def __init__(self):
        """初始化姿态分析器"""
        # MediaPipe设置（性能优化）
        self.pose = mp_pose.Pose(
            static_image_mode=False,
            model_complexity=0,  # 降低模型复杂度：1→0，大幅提升性能
            smooth_landmarks=True,
            min_detection_confidence=0.7,  # 提高阈值减少计算
            min_tracking_confidence=0.7    # 提高阈值减少计算
        )
        
        # 上半身关键点索引
        self.UPPER_BODY_LANDMARKS = {
            'left_shoulder': mp_pose.PoseLandmark.LEFT_SHOULDER.value,
            'right_shoulder': mp_pose.PoseLandmark.RIGHT_SHOULDER.value,
            'left_elbow': mp_pose.PoseLandmark.LEFT_ELBOW.value,
            'right_elbow': mp_pose.PoseLandmark.RIGHT_ELBOW.value,
            'left_wrist': mp_pose.PoseLandmark.LEFT_WRIST.value,
            'right_wrist': mp_pose.PoseLandmark.RIGHT_WRIST.value,
            'left_hip': mp_pose.PoseLandmark.LEFT_HIP.value,
            'right_hip': mp_pose.PoseLandmark.RIGHT_HIP.value,
            'nose': mp_pose.PoseLandmark.NOSE.value,
        }
        
        # 基线值和阈值
        self.baseline_pose = None
        self.baseline_established = False
        self.baseline_frames = 0
        self.required_baseline_frames = 15  # 减少基线帧数，提高灵敏度
        
        # 历史数据缓冲
        self.buffer_size = config.BUFFER_SIZE
        self.posture_history = deque(maxlen=self.buffer_size)
        self.arm_movement_history = deque(maxlen=self.buffer_size)
        self.hand_to_face_history = deque(maxlen=self.buffer_size)
        self.shoulder_tension_history = deque(maxlen=self.buffer_size)
        self.asymmetry_history = deque(maxlen=self.buffer_size)
        self.barrier_gestures_history = deque(maxlen=self.buffer_size)
        
        # 当前指标
        self.current_metrics = {
            'posture_change': 0.0,
            'arm_activity': 0.0,
            'hand_to_face': 0.0,
            'shoulder_tension': 0.0,
            'body_asymmetry': 0.0,
            'barrier_gestures': 0.0,
            'abnormality_score': 0.0
        }
        
        # 实时姿势数据
        self.landmarks = None
        self.landmark_visibility = None
        self.last_processed_time = time.time()
        self.last_landmarks = None  # 用于计算运动
        
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """处理单帧视频并分析姿势"""
        try:
            # 转换为RGB格式
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 获取图像尺寸
            image_height, image_width, _ = frame.shape
            
            # 处理图像获取姿势关键点
            results = self.pose.process(rgb_frame)
            
            # 调试：检测状态
            if not hasattr(self, '_pose_detect_count'):
                self._pose_detect_count = 0
                self._pose_detected_count = 0
            self._pose_detect_count += 1
            
            # 如果检测到关键点
            if results.pose_landmarks:
                self._pose_detected_count += 1
                
                # 提取关键点
                self.extract_landmarks(results.pose_landmarks, image_width, image_height)
                
                # 绘制AR骨架
                self.draw_pose_landmarks(frame, results.pose_landmarks)
                
                # 分析姿势
                self.analyze_pose()
                
                # 调试输出
                if self._pose_detect_count <= 5 or self._pose_detect_count % 30 == 0:
                    metrics = self.get_current_metrics()
                    print(f"[肢体分析器] 第{self._pose_detect_count}帧，检测到姿态 ({self._pose_detected_count}/{self._pose_detect_count})")
                    print(f"  当前指标:")
                    print(f"    posture_change: {metrics.get('posture_change', 0):.3f}")
                    print(f"    arm_activity: {metrics.get('arm_activity', 0):.3f}")
                    print(f"    hand_to_face: {metrics.get('hand_to_face', 0):.3f}")
            else:
                # 未检测到姿态
                if self._pose_detect_count <= 5 or self._pose_detect_count % 30 == 0:
                    print(f"[肢体分析器] 第{self._pose_detect_count}帧，未检测到姿态！")
            
            # 返回标注的图像和分析结果
            return frame, self.get_current_metrics()
        except Exception as e:
            print(f"姿态分析错误: {e}")
            import traceback
            traceback.print_exc()
            return frame, self.get_default_pose_metrics()
        
    def extract_landmarks(self, pose_landmarks, image_width: int, image_height: int):
        """提取并存储关键点数据"""
        # 初始化关键点坐标和可见性数组
        self.landmarks = {}
        self.landmark_visibility = {}
        
        # 提取上半身关键点
        for name, idx in self.UPPER_BODY_LANDMARKS.items():
            landmark = pose_landmarks.landmark[idx]
            
            # 转换为像素坐标
            self.landmarks[name] = (
                landmark.x * image_width,
                landmark.y * image_height,
                landmark.z * image_width
            )
            
            # 存储可见性
            self.landmark_visibility[name] = landmark.visibility
    
    def draw_pose_landmarks(self, frame: np.ndarray, pose_landmarks):
        """在图像上绘制AR骨架"""
        # 绘制姿势关键点和连接
        mp_drawing.draw_landmarks(
            frame,
            pose_landmarks,
            mp_pose.POSE_CONNECTIONS,
            landmark_drawing_spec=mp_drawing_styles.get_default_pose_landmarks_style()
        )
    
    def analyze_pose(self):
        """分析当前帧的姿势，计算各项指标"""
        current_time = time.time()
        
        # 如果基线尚未建立，先建立基线
        if not self.baseline_established:
            self.establish_baseline()
            return
        
        # 计算各项指标
        posture_change = self.calculate_posture_change()
        arm_activity = self.calculate_arm_activity()
        hand_to_face = self.calculate_hand_to_face()
        shoulder_tension = self.calculate_shoulder_tension()
        body_asymmetry = self.calculate_body_asymmetry()
        barrier_gestures = self.calculate_barrier_gestures()
        
        # 更新历史记录
        self.posture_history.append({
            'timestamp': current_time,
            'value': posture_change
        })
        
        self.arm_movement_history.append({
            'timestamp': current_time,
            'value': arm_activity,
            'landmarks': self.landmarks.copy()  # 保存当前landmarks用于下一帧计算
        })
        
        self.hand_to_face_history.append({
            'timestamp': current_time,
            'value': hand_to_face
        })
        
        self.shoulder_tension_history.append({
            'timestamp': current_time,
            'value': shoulder_tension
        })
        
        self.asymmetry_history.append({
            'timestamp': current_time,
            'value': body_asymmetry
        })
        
        self.barrier_gestures_history.append({
            'timestamp': current_time,
            'value': barrier_gestures
        })
        
        # 更新当前指标
        self.current_metrics['posture_change'] = posture_change
        self.current_metrics['arm_activity'] = arm_activity
        self.current_metrics['hand_to_face'] = hand_to_face
        self.current_metrics['shoulder_tension'] = shoulder_tension
        self.current_metrics['body_asymmetry'] = body_asymmetry
        self.current_metrics['barrier_gestures'] = barrier_gestures
        
        # 计算综合异常评分
        abnormality = self.calculate_abnormality_score(
            posture_change, arm_activity, hand_to_face,
            shoulder_tension, body_asymmetry, barrier_gestures
        )
        
        self.current_metrics['abnormality_score'] = abnormality
        
        # 更新上次处理时间
        self.last_processed_time = current_time
        
        # 保存当前landmarks用于下一帧比较
        self.last_landmarks = self.landmarks.copy()
    
    def establish_baseline(self):
        """建立姿势基线"""
        if self.landmarks is None:
            return
            
        self.baseline_frames += 1
        
        # 如果达到所需帧数，使用最后一帧作为基线
        if self.baseline_frames >= self.required_baseline_frames:
            self.baseline_pose = self.landmarks.copy()
            self.baseline_established = True
            print(f"[姿态分析] 基线已建立")
    
    def calculate_posture_change(self) -> float:
        """计算姿势变化幅度"""
        if not self.baseline_established or not self.landmarks:
            return 0.0
        
        # 选择关键点进行比较
        key_points = ['left_shoulder', 'right_shoulder', 'left_hip', 'right_hip']
        
        total_change = 0.0
        valid_points = 0
        
        for point in key_points:
            if (point in self.landmarks and point in self.baseline_pose and
                self.landmark_visibility.get(point, 0) > 0.7):
                
                current_pos = self.landmarks[point]
                baseline_pos = self.baseline_pose[point]
                
                # 计算欧氏距离
                change = math.sqrt(
                    (current_pos[0] - baseline_pos[0]) ** 2 +
                    (current_pos[1] - baseline_pos[1]) ** 2 +
                    (current_pos[2] - baseline_pos[2]) ** 2
                )
                
                total_change += change
                valid_points += 1
        
        if valid_points == 0:
            return 0.0
        
        avg_change = total_change / valid_points
        
        # 归一化为0-1范围，最大变化阈值为80像素（提高灵敏度）
        normalized_change = min(1.0, avg_change / 80.0)
        return normalized_change
    
    def calculate_arm_activity(self) -> float:
        """计算手臂活动强度"""
        if not self.landmarks or len(self.arm_movement_history) < 1:
            return 0.0
            
        arm_points = ['left_wrist', 'right_wrist', 'left_elbow', 'right_elbow']
        
        total_movement = 0.0
        valid_points = 0
        
        # 从历史中获取上一帧的位置
        if len(self.arm_movement_history) > 0 and 'landmarks' in self.arm_movement_history[-1]:
            prev_landmarks = self.arm_movement_history[-1]['landmarks']
            
            for point in arm_points:
                if (point in self.landmarks and point in prev_landmarks and
                    self.landmark_visibility.get(point, 0) > 0.7):
                    
                    curr_pos = self.landmarks[point]
                    prev_pos = prev_landmarks[point]
                    
                    # 计算位移
                    movement = math.sqrt(
                        (curr_pos[0] - prev_pos[0]) ** 2 +
                        (curr_pos[1] - prev_pos[1]) ** 2
                    )
                    
                    total_movement += movement
                    valid_points += 1
        
        if valid_points == 0:
            return 0.0
        
        avg_movement = total_movement / valid_points
        
        # 归一化为0-1范围，最大移动阈值为30像素/帧（提高灵敏度）
        normalized_activity = min(1.0, avg_movement / 30.0)
        return normalized_activity
    
    def calculate_hand_to_face(self) -> float:
        """计算手接触面部程度"""
        if not self.landmarks:
            return 0.0
        
        hand_points = ['left_wrist', 'right_wrist']
        face_point = 'nose'
        
        min_distance = float('inf')
        
        if face_point in self.landmarks:
            face_pos = self.landmarks[face_point]
            
            for hand_point in hand_points:
                # 降低可见性要求到0.5，提高检测灵敏度
                if (hand_point in self.landmarks and
                    self.landmark_visibility.get(hand_point, 0) > 0.5):
                    
                    hand_pos = self.landmarks[hand_point]
                    
                    # 计算距离
                    distance = math.sqrt(
                        (hand_pos[0] - face_pos[0]) ** 2 +
                        (hand_pos[1] - face_pos[1]) ** 2
                    )
                    
                    if distance < min_distance:
                        min_distance = distance
        
        if min_distance == float('inf'):
            return 0.0
        
        # 手到面部距离阈值为150像素（更宽容的检测范围）
        contact_threshold = 150
        
        if min_distance < contact_threshold:
            contact_level = 1.0 - (min_distance / contact_threshold)
            # 增加一个放大系数，使数值更明显
            return min(1.0, contact_level * 1.5)
        else:
            return 0.0
    
    def calculate_shoulder_tension(self) -> float:
        """计算肩部紧张度"""
        if not self.baseline_established or not self.landmarks:
            return 0.0
        
        shoulder_points = ['left_shoulder', 'right_shoulder']
        
        total_elevation = 0.0
        valid_points = 0
        
        for point in shoulder_points:
            if (point in self.landmarks and point in self.baseline_pose and
                self.landmark_visibility.get(point, 0) > 0.7):
                
                current_y = self.landmarks[point][1]
                baseline_y = self.baseline_pose[point][1]
                
                # 肩部抬升
                elevation = max(0, baseline_y - current_y)
                
                total_elevation += elevation
                valid_points += 1
        
        if valid_points == 0:
            return 0.0
        
        avg_elevation = total_elevation / valid_points
        
        # 归一化为0-1范围，最大抬升阈值为20像素（提高灵敏度）
        normalized_tension = min(1.0, avg_elevation / 20.0)
        return normalized_tension
    
    def calculate_body_asymmetry(self) -> float:
        """计算身体不对称度"""
        if not self.landmarks:
            return 0.0
        
        # 对称点对
        point_pairs = [
            ('left_shoulder', 'right_shoulder'),
            ('left_elbow', 'right_elbow'),
            ('left_wrist', 'right_wrist'),
        ]
        
        total_asymmetry = 0.0
        valid_pairs = 0
        
        for left_point, right_point in point_pairs:
            if (left_point in self.landmarks and right_point in self.landmarks and
                self.landmark_visibility.get(left_point, 0) > 0.7 and
                self.landmark_visibility.get(right_point, 0) > 0.7):
                
                left_pos = self.landmarks[left_point]
                right_pos = self.landmarks[right_point]
                
                # Y轴距离差异的绝对值
                y_diff = abs(left_pos[1] - right_pos[1])
                
                # 归一化
                asymmetry = y_diff / 40.0  # 提高灵敏度
                total_asymmetry += asymmetry
                valid_pairs += 1
        
        if valid_pairs == 0:
            return 0.0
        
        avg_asymmetry = total_asymmetry / valid_pairs
        
        return min(1.0, avg_asymmetry)
    
    def calculate_barrier_gestures(self) -> float:
        """计算自我保护姿势指数"""
        if not self.landmarks:
            return 0.0
        
        barrier_score = 0.0
        
        # 检查手臂交叉 - 降低可见性要求到0.5，提高检测灵敏度
        if ('left_wrist' in self.landmarks and 'right_wrist' in self.landmarks and
            'left_shoulder' in self.landmarks and 'right_shoulder' in self.landmarks and
            self.landmark_visibility.get('left_wrist', 0) > 0.5 and
            self.landmark_visibility.get('right_wrist', 0) > 0.5):
            
            left_wrist = self.landmarks['left_wrist']
            right_wrist = self.landmarks['right_wrist']
            left_shoulder = self.landmarks['left_shoulder']
            right_shoulder = self.landmarks['right_shoulder']
            
            center_x = (left_shoulder[0] + right_shoulder[0]) / 2
            
            # 检查左手是否接近或越过身体中线向右
            left_wrist_on_right = left_wrist[0] > center_x - 30  # 放宽30像素
            
            # 检查右手是否接近或越过身体中线向左
            right_wrist_on_left = right_wrist[0] < center_x + 30  # 放宽30像素
            
            # 检查手腕是否在胸前区域（更宽松的范围）
            chest_y_top = (left_shoulder[1] + right_shoulder[1]) / 2 - 50
            chest_y_bottom = (left_shoulder[1] + right_shoulder[1]) / 2 + 150
            wrists_at_chest_area = (
                (chest_y_top < left_wrist[1] < chest_y_bottom) or
                (chest_y_top < right_wrist[1] < chest_y_bottom)
            )
            
            # 计算手腕之间的距离
            wrist_distance = abs(left_wrist[0] - right_wrist[0])
            shoulder_width = abs(left_shoulder[0] - right_shoulder[0])
            
            # 如果手腕距离小于肩宽，可能是防御姿势
            if wrist_distance < shoulder_width * 0.8:
                barrier_score += 0.3
            
            # 如果手在身体中线附近
            if (left_wrist_on_right or right_wrist_on_left) and wrists_at_chest_area:
                barrier_score += 0.4
                
                # 如果两只手都交叉过中线
                if left_wrist_on_right and right_wrist_on_left:
                    barrier_score += 0.3
        
        return min(1.0, barrier_score)
    
    def calculate_abnormality_score(
        self, posture_change: float, arm_activity: float, hand_to_face: float,
        shoulder_tension: float, body_asymmetry: float, barrier_gestures: float
    ) -> float:
        """计算综合异常评分"""
        # 设置各指标权重
        weights = {
            'posture_change': 0.15,
            'arm_activity': 0.15,
            'hand_to_face': 0.25,  # 增加权重
            'shoulder_tension': 0.15,
            'body_asymmetry': 0.1,
            'barrier_gestures': 0.2
        }
        
        # 计算加权平均
        abnormality = (
            weights['posture_change'] * posture_change +
            weights['arm_activity'] * (1.0 - arm_activity) +  # 手臂活动减少是异常信号
            weights['hand_to_face'] * hand_to_face +
            weights['shoulder_tension'] * shoulder_tension +
            weights['body_asymmetry'] * body_asymmetry +
            weights['barrier_gestures'] * barrier_gestures
        )
        
        return abnormality
    
    def get_current_metrics(self) -> Dict:
        """获取当前姿势分析指标"""
        return self.current_metrics.copy()
    
    def get_default_pose_metrics(self) -> Dict:
        """获取默认姿态指标"""
        return {
            'posture_change': 0.0,
            'arm_activity': 0.0,
            'hand_to_face': 0.0,
            'shoulder_tension': 0.0,
            'body_asymmetry': 0.0,
            'barrier_gestures': 0.0,
            'abnormality_score': 0.0
        }
    
    def reset(self):
        """重置分析器状态"""
        self.baseline_established = False
        self.baseline_frames = 0
        self.baseline_pose = None
        
        self.posture_history.clear()
        self.arm_movement_history.clear()
        self.hand_to_face_history.clear()
        self.shoulder_tension_history.clear()
        self.asymmetry_history.clear()
        self.barrier_gestures_history.clear()
        
        # 重置当前指标
        for key in self.current_metrics:
            self.current_metrics[key] = 0.0
        
        print("[姿态分析] 分析器已重置")

