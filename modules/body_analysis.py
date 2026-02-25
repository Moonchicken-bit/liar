import numpy as np
import time
from collections import deque

class BodyAnalysis:
    def __init__(self):
        # 关键点索引 (MediaPipe Pose)
        self.POSE_LANDMARKS = {
            'nose': 0,
            'left_shoulder': 11,
            'right_shoulder': 12,
            'left_elbow': 13,
            'right_elbow': 14,
            'left_wrist': 15,
            'right_wrist': 16,
            'left_hip': 23,
            'right_hip': 24,
            'left_knee': 25,
            'right_knee': 26,
            'left_ankle': 27,
            'right_ankle': 28
        }
        
        # 面部关键点
        self.FACE_LANDMARKS = {
            'nose': 0,
            'left_eye': 2,
            'right_eye': 5,
            'mouth_left': 9,
            'mouth_right': 10
        }
        
        # 历史记录
        self.joint_angles_history = deque(maxlen=90)  # 3秒的关节角度历史 (30fps)
        self.self_touch_history = deque(maxlen=90)  # 自我触摸历史
        self.barrier_pose_history = deque(maxlen=90)  # 屏障姿势历史
        self.body_orientation_history = deque(maxlen=90)  # 身体朝向历史
        
        # 动作计数
        self.self_touch_count = 0  # 自我触摸次数
        self.barrier_pose_count = 0  # 屏障姿势次数
        self.orientation_change_count = 0  # 朝向变化次数
        
        # 上次更新时间
        self.last_update_time = time.time()
        
        # 初始身体朝向
        self.initial_orientation = None
        
        # 运动能量历史
        self.motion_energy_history = deque(maxlen=30)  # 1秒的运动能量历史
        self.previous_landmarks = None
    
    def calculate_joint_angles(self, pose_landmarks):
        """计算关节角度"""
        angles = {}
        
        # 提取关键点坐标
        landmarks = {}
        for name, idx in self.POSE_LANDMARKS.items():
            landmarks[name] = np.array([
                pose_landmarks.landmark[idx].x,
                pose_landmarks.landmark[idx].y,
                pose_landmarks.landmark[idx].z
            ])
        
        # 计算左肘角度
        if all(k in landmarks for k in ['left_shoulder', 'left_elbow', 'left_wrist']):
            v1 = landmarks['left_shoulder'] - landmarks['left_elbow']
            v2 = landmarks['left_wrist'] - landmarks['left_elbow']
            angles['left_elbow'] = self.angle_between_vectors(v1, v2)
        
        # 计算右肘角度
        if all(k in landmarks for k in ['right_shoulder', 'right_elbow', 'right_wrist']):
            v1 = landmarks['right_shoulder'] - landmarks['right_elbow']
            v2 = landmarks['right_wrist'] - landmarks['right_elbow']
            angles['right_elbow'] = self.angle_between_vectors(v1, v2)
        
        # 计算左肩角度
        if all(k in landmarks for k in ['left_hip', 'left_shoulder', 'left_elbow']):
            v1 = landmarks['left_hip'] - landmarks['left_shoulder']
            v2 = landmarks['left_elbow'] - landmarks['left_shoulder']
            angles['left_shoulder'] = self.angle_between_vectors(v1, v2)
        
        # 计算右肩角度
        if all(k in landmarks for k in ['right_hip', 'right_shoulder', 'right_elbow']):
            v1 = landmarks['right_hip'] - landmarks['right_shoulder']
            v2 = landmarks['right_elbow'] - landmarks['right_shoulder']
            angles['right_shoulder'] = self.angle_between_vectors(v1, v2)
        
        # 计算躯干角度 (肩膀线与垂直线的夹角)
        if all(k in landmarks for k in ['left_shoulder', 'right_shoulder']):
            shoulder_line = landmarks['right_shoulder'] - landmarks['left_shoulder']
            vertical = np.array([0, 1, 0])
            angles['torso_tilt'] = self.angle_between_vectors(shoulder_line, vertical)
        
        return angles
    
    def angle_between_vectors(self, v1, v2):
        """计算两个向量之间的角度 (度)"""
        v1_norm = v1 / np.linalg.norm(v1) if np.linalg.norm(v1) > 0 else v1
        v2_norm = v2 / np.linalg.norm(v2) if np.linalg.norm(v2) > 0 else v2
        dot_product = np.clip(np.dot(v1_norm, v2_norm), -1.0, 1.0)
        angle_rad = np.arccos(dot_product)
        angle_deg = np.degrees(angle_rad)
        return angle_deg
    
    def detect_self_touch(self, pose_landmarks):
        """检测自我触摸行为 (手触碰脸部或颈部)"""
        # 提取关键点坐标
        landmarks = {}
        for name, idx in self.POSE_LANDMARKS.items():
            landmarks[name] = np.array([
                pose_landmarks.landmark[idx].x,
                pose_landmarks.landmark[idx].y,
                pose_landmarks.landmark[idx].z
            ])
        
        for name, idx in self.FACE_LANDMARKS.items():
            landmarks[name] = np.array([
                pose_landmarks.landmark[idx].x,
                pose_landmarks.landmark[idx].y,
                pose_landmarks.landmark[idx].z
            ])
        
        # 检测左手触碰脸部
        left_hand_to_face = False
        if 'left_wrist' in landmarks and 'nose' in landmarks:
            dist = np.linalg.norm(landmarks['left_wrist'] - landmarks['nose'])
            if dist < 0.2:  # 阈值可调整
                left_hand_to_face = True
        
        # 检测右手触碰脸部
        right_hand_to_face = False
        if 'right_wrist' in landmarks and 'nose' in landmarks:
            dist = np.linalg.norm(landmarks['right_wrist'] - landmarks['nose'])
            if dist < 0.2:  # 阈值可调整
                right_hand_to_face = True
        
        return left_hand_to_face or right_hand_to_face
    
    def detect_barrier_pose(self, pose_landmarks):
        """检测屏障姿势 (手臂交叉)"""
        # 提取关键点坐标
        landmarks = {}
        for name, idx in self.POSE_LANDMARKS.items():
            landmarks[name] = np.array([
                pose_landmarks.landmark[idx].x,
                pose_landmarks.landmark[idx].y,
                pose_landmarks.landmark[idx].z
            ])
        
        # 检测手臂交叉
        arms_crossed = False
        if all(k in landmarks for k in ['left_wrist', 'right_wrist', 'left_shoulder', 'right_shoulder']):
            # 检查左手腕是否在右肩的右侧
            left_wrist_right_of_right_shoulder = landmarks['left_wrist'][0] > landmarks['right_shoulder'][0]
            
            # 检查右手腕是否在左肩的左侧
            right_wrist_left_of_left_shoulder = landmarks['right_wrist'][0] < landmarks['left_shoulder'][0]
            
            # 检查手腕是否在肩膀以下
            wrists_below_shoulders = (landmarks['left_wrist'][1] > landmarks['left_shoulder'][1] and
                                     landmarks['right_wrist'][1] > landmarks['right_shoulder'][1])
            
            # 综合判断
            arms_crossed = (left_wrist_right_of_right_shoulder or right_wrist_left_of_left_shoulder) and wrists_below_shoulders
        
        return arms_crossed
    
    def calculate_body_orientation(self, pose_landmarks):
        """计算身体朝向"""
        # 提取关键点坐标
        landmarks = {}
        for name, idx in self.POSE_LANDMARKS.items():
            landmarks[name] = np.array([
                pose_landmarks.landmark[idx].x,
                pose_landmarks.landmark[idx].y,
                pose_landmarks.landmark[idx].z
            ])
        
        # 使用肩膀线计算朝向
        if all(k in landmarks for k in ['left_shoulder', 'right_shoulder']):
            shoulder_line = landmarks['right_shoulder'] - landmarks['left_shoulder']
            
            # 正向化
            shoulder_line = shoulder_line / np.linalg.norm(shoulder_line) if np.linalg.norm(shoulder_line) > 0 else shoulder_line
            
            # 初始化初始朝向
            if self.initial_orientation is None:
                self.initial_orientation = shoulder_line
            
            # 计算与初始朝向的角度
            orientation_angle = self.angle_between_vectors(shoulder_line, self.initial_orientation)
            
            return orientation_angle
        
        return 0
    
    def calculate_gesture_activity_index(self, joint_angles):
        """计算手势活动度指数"""
        if not joint_angles or len(self.joint_angles_history) < 2:
            return 0
        
        # 计算关节角度变化
        angle_changes = []
        
        for i in range(1, len(self.joint_angles_history)):
            prev_angles = self.joint_angles_history[i-1]
            curr_angles = self.joint_angles_history[i]
            
            # 计算共有关节的角度变化
            common_joints = set(prev_angles.keys()) & set(curr_angles.keys())
            if common_joints:
                avg_change = np.mean([abs(curr_angles[j] - prev_angles[j]) for j in common_joints])
                angle_changes.append(avg_change)
        
        # 计算活动度指数 (最近变化的平均值)
        activity_index = np.mean(angle_changes) if angle_changes else 0
        
        return activity_index
    
    def calculate_motion_energy(self, pose_landmarks):
        """计算运动能量 (各部位的运动强度)"""
        if self.previous_landmarks is None:
            self.previous_landmarks = pose_landmarks
            return {}
        
        energy_map = {}
        
        # 计算各关键点的运动能量
        for name, idx in self.POSE_LANDMARKS.items():
            prev_pos = np.array([
                self.previous_landmarks.landmark[idx].x,
                self.previous_landmarks.landmark[idx].y,
                self.previous_landmarks.landmark[idx].z
            ])
            
            curr_pos = np.array([
                pose_landmarks.landmark[idx].x,
                pose_landmarks.landmark[idx].y,
                pose_landmarks.landmark[idx].z
            ])
            
            # 计算位移
            displacement = np.linalg.norm(curr_pos - prev_pos)
            
            # 存储能量值
            energy_map[name] = displacement
        
        # 更新上一帧的关键点
        self.previous_landmarks = pose_landmarks
        
        # 添加到历史记录
        self.motion_energy_history.append(energy_map)
        
        return energy_map
    
    def detect_abnormal_stiffness(self):
        """检测异常僵硬"""
        if len(self.motion_energy_history) < 10:  # 至少需要10帧数据
            return False
        
        # 计算平均运动能量
        avg_energy = 0
        count = 0
        
        for energy_map in self.motion_energy_history:
            for _, energy in energy_map.items():
                avg_energy += energy
                count += 1
        
        avg_energy = avg_energy / count if count > 0 else 0
        
        # 如果平均能量低于阈值，认为是异常僵硬
        STIFFNESS_THRESHOLD = 0.001
        return avg_energy < STIFFNESS_THRESHOLD
    
    def detect_abnormal_agitation(self):
        """检测异常躁动"""
        if len(self.motion_energy_history) < 10:  # 至少需要10帧数据
            return False
        
        # 计算平均运动能量
        avg_energy = 0
        count = 0
        
        for energy_map in self.motion_energy_history:
            for _, energy in energy_map.items():
                avg_energy += energy
                count += 1
        
        avg_energy = avg_energy / count if count > 0 else 0
        
        # 如果平均能量高于阈值，认为是异常躁动
        AGITATION_THRESHOLD = 0.01
        return avg_energy > AGITATION_THRESHOLD
    
    def analyze(self, pose_landmarks):
        """分析身体姿态数据"""
        if pose_landmarks is None:
            # 返回默认值
            return {
                "gesture_activity_index": 0,
                "self_touch_frequency": 0,
                "barrier_pose_frequency": 0,
                "orientation_change_frequency": 0,
                "is_stiff": False,
                "is_agitated": False,
                "joint_angles": {},
                "motion_energy": {},
                "is_suspicious": False
            }
        
        # 计算关节角度
        joint_angles = self.calculate_joint_angles(pose_landmarks)
        self.joint_angles_history.append(joint_angles)
        
        # 检测自我触摸
        self_touch = self.detect_self_touch(pose_landmarks)
        self.self_touch_history.append(self_touch)
        
        # 检测屏障姿势
        barrier_pose = self.detect_barrier_pose(pose_landmarks)
        self.barrier_pose_history.append(barrier_pose)
        
        # 计算身体朝向
        orientation = self.calculate_body_orientation(pose_landmarks)
        
        # 检测朝向变化
        orientation_change = False
        if len(self.body_orientation_history) > 0:
            prev_orientation = self.body_orientation_history[-1]
            if abs(orientation - prev_orientation) > 30:  # 30度阈值
                orientation_change = True
                self.orientation_change_count += 1
        
        self.body_orientation_history.append(orientation)
        
        # 更新动作计数
        current_time = time.time()
        time_diff = current_time - self.last_update_time
        self.last_update_time = current_time
        
        if self_touch:
            self.self_touch_count += 1
        
        if barrier_pose:
            self.barrier_pose_count += 1
        
        # 计算频率 (次/分钟)
        time_window = 60  # 1分钟
        self_touch_frequency = (self.self_touch_count / time_window) * 60 if time_window > 0 else 0
        barrier_pose_frequency = (self.barrier_pose_count / time_window) * 60 if time_window > 0 else 0
        orientation_change_frequency = (self.orientation_change_count / time_window) * 60 if time_window > 0 else 0
        
        # 每分钟重置计数
        if current_time % 60 < time_diff:
            self.self_touch_count = 0
            self.barrier_pose_count = 0
            self.orientation_change_count = 0
        
        # 计算手势活动度指数
        gesture_activity_index = self.calculate_gesture_activity_index(joint_angles)
        
        # 计算运动能量
        motion_energy = self.calculate_motion_energy(pose_landmarks)
        
        # 检测异常僵硬和躁动
        is_stiff = self.detect_abnormal_stiffness()
        is_agitated = self.detect_abnormal_agitation()
        
        # 可疑性评估
        is_suspicious = False
        
        # 频繁自我触摸
        if self_touch_frequency > 10:
            is_suspicious = True
        
        # 持续屏障姿势
        if barrier_pose_frequency > 5:
            is_suspicious = True
        
        # 频繁朝向变化
        if orientation_change_frequency > 8:
            is_suspicious = True
        
        # 异常僵硬或躁动
        if is_stiff or is_agitated:
            is_suspicious = True
        
        return {
            "gesture_activity_index": float(gesture_activity_index),
            "self_touch_frequency": float(self_touch_frequency),
            "barrier_pose_frequency": float(barrier_pose_frequency),
            "orientation_change_frequency": float(orientation_change_frequency),
            "is_stiff": is_stiff,
            "is_agitated": is_agitated,
            "joint_angles": {k: float(v) for k, v in joint_angles.items()},
            "motion_energy": {k: float(v) for k, v in motion_energy.items()} if motion_energy else {},
            "is_suspicious": is_suspicious
        }
