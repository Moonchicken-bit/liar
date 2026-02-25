import numpy as np
import time
from collections import deque

class HeadAnalysis:
    def __init__(self):
        # 头部关键点索引 (MediaPipe FaceMesh)
        self.HEAD_INDICES = [10, 152, 127, 93, 234, 454, 323, 361, 4, 61, 291, 199]
        
        # 头部运动历史
        self.head_rotation_history = deque(maxlen=90)  # 3秒的头部旋转历史 (30fps)
        self.head_movement_timestamps = deque(maxlen=90)
        
        # 初始化头部姿态
        self.initial_pose = None
        self.last_pose = None
        self.last_update_time = time.time()
        
        # 运动参数
        self.nod_count = 0  # 点头次数
        self.shake_count = 0  # 摇头次数
        self.tilt_count = 0  # 倾斜次数
        
        # 异常检测阈值
        self.STIFFNESS_THRESHOLD = 0.01  # 僵硬阈值
        self.JITTER_THRESHOLD = 0.1  # 抖动阈值
    
    def calculate_head_pose(self, face_landmarks):
        """计算头部姿态"""
        # 提取头部关键点
        head_points = np.array([(face_landmarks.landmark[idx].x, 
                                face_landmarks.landmark[idx].y, 
                                face_landmarks.landmark[idx].z) for idx in self.HEAD_INDICES])
        
        # 计算头部中心
        head_center = np.mean(head_points, axis=0)
        
        # 如果初始姿态未设置，将当前姿态设为初始姿态
        if self.initial_pose is None:
            self.initial_pose = head_center
        
        # 计算相对于初始姿态的旋转
        relative_pose = head_center - self.initial_pose
        
        # 更新上次姿态
        self.last_pose = head_center
        
        return relative_pose
    
    def detect_head_movement(self, current_pose):
        """检测头部运动类型"""
        if self.last_pose is None:
            return 0, 0, 0  # 无运动
        
        # 计算与上次姿态的差异
        dx = current_pose[0] - self.last_pose[0]  # 左右移动 (X轴)
        dy = current_pose[1] - self.last_pose[1]  # 上下移动 (Y轴)
        dz = current_pose[2] - self.last_pose[2]  # 前后移动 (Z轴)
        
        # 运动阈值
        MOVEMENT_THRESHOLD = 0.005
        
        # 检测点头 (Y轴变化)
        nod = 1 if abs(dy) > MOVEMENT_THRESHOLD else 0
        
        # 检测摇头 (X轴变化)
        shake = 1 if abs(dx) > MOVEMENT_THRESHOLD else 0
        
        # 检测倾斜 (Z轴变化)
        tilt = 1 if abs(dz) > MOVEMENT_THRESHOLD else 0
        
        return nod, shake, tilt
    
    def calculate_movement_frequency(self, movement_type):
        """计算特定运动的频率"""
        current_time = time.time()
        count = 0
        
        # 计算过去3秒内的运动次数
        three_seconds_ago = current_time - 3
        
        for i, timestamp in enumerate(self.head_movement_timestamps):
            if timestamp > three_seconds_ago:
                if movement_type == 'nod' and self.head_rotation_history[i][0] > 0:
                    count += 1
                elif movement_type == 'shake' and self.head_rotation_history[i][1] > 0:
                    count += 1
                elif movement_type == 'tilt' and self.head_rotation_history[i][2] > 0:
                    count += 1
        
        # 计算频率 (次/秒)
        frequency = count / 3.0
        
        return frequency
    
    def calculate_movement_amplitude(self):
        """计算头部运动幅度"""
        if len(self.head_rotation_history) < 2:
            return 0, 0, 0
            
        # 计算X、Y、Z轴的最大变化幅度
        x_values = [pose[0] for pose in self.head_rotation_history]
        y_values = [pose[1] for pose in self.head_rotation_history]
        z_values = [pose[2] for pose in self.head_rotation_history]
        
        x_amplitude = max(x_values) - min(x_values)
        y_amplitude = max(y_values) - min(y_values)
        z_amplitude = max(z_values) - min(z_values)
        
        return x_amplitude, y_amplitude, z_amplitude
    
    def calculate_movement_smoothness(self):
        """计算头部运动流畅度"""
        if len(self.head_rotation_history) < 3:
            return 1.0  # 默认为最流畅
            
        # 计算连续姿态之间的加速度变化
        accelerations = []
        
        for i in range(2, len(self.head_rotation_history)):
            pos_t = np.array(self.head_rotation_history[i])
            pos_t_1 = np.array(self.head_rotation_history[i-1])
            pos_t_2 = np.array(self.head_rotation_history[i-2])
            
            # 计算速度
            vel_t = pos_t - pos_t_1
            vel_t_1 = pos_t_1 - pos_t_2
            
            # 计算加速度
            acc = vel_t - vel_t_1
            
            # 加速度大小
            acc_magnitude = np.linalg.norm(acc)
            accelerations.append(acc_magnitude)
        
        # 加速度变化的标准差作为流畅度的反向指标
        # 标准差越大，运动越不流畅
        smoothness = 1.0 / (1.0 + np.std(accelerations)) if accelerations else 1.0
        
        return smoothness
    
    def detect_stiffness(self):
        """检测异常僵硬"""
        if len(self.head_rotation_history) < 30:  # 至少需要1秒的数据
            return False
            
        # 计算头部运动的总变化量
        total_movement = 0
        
        for i in range(1, len(self.head_rotation_history)):
            movement = np.linalg.norm(np.array(self.head_rotation_history[i]) - 
                                     np.array(self.head_rotation_history[i-1]))
            total_movement += movement
        
        # 平均每帧的运动量
        avg_movement = total_movement / (len(self.head_rotation_history) - 1)
        
        # 如果平均运动量小于阈值，认为是异常僵硬
        return avg_movement < self.STIFFNESS_THRESHOLD
    
    def analyze(self, face_landmarks):
        """分析头部数据"""
        if face_landmarks is None:
            # 返回默认值
            return {
                "nod_frequency": 0,
                "shake_frequency": 0,
                "tilt_frequency": 0,
                "x_amplitude": 0,
                "y_amplitude": 0,
                "z_amplitude": 0,
                "movement_smoothness": 1.0,
                "is_stiff": False,
                "rotation_x": 0,
                "rotation_y": 0,
                "rotation_z": 0,
                "rotation_history": [[0, 0, 0]] * 30,  # 默认30帧的历史
                "is_suspicious": False
            }
        
        # 计算头部姿态
        head_pose = self.calculate_head_pose(face_landmarks)
        
        # 检测头部运动
        nod, shake, tilt = self.detect_head_movement(head_pose)
        
        # 更新计数
        self.nod_count += nod
        self.shake_count += shake
        self.tilt_count += tilt
        
        # 更新历史记录
        current_time = time.time()
        self.head_rotation_history.append((float(head_pose[0]), float(head_pose[1]), float(head_pose[2])))
        self.head_movement_timestamps.append(current_time)
        
        # 计算运动频率
        nod_frequency = self.calculate_movement_frequency('nod')
        shake_frequency = self.calculate_movement_frequency('shake')
        tilt_frequency = self.calculate_movement_frequency('tilt')
        
        # 计算运动幅度
        x_amplitude, y_amplitude, z_amplitude = self.calculate_movement_amplitude()
        
        # 计算运动流畅度
        movement_smoothness = self.calculate_movement_smoothness()
        
        # 检测异常僵硬
        is_stiff = self.detect_stiffness()
        
        # 可疑性评估
        is_suspicious = False
        
        # 异常僵硬
        if is_stiff:
            is_suspicious = True
        
        # 运动不流畅
        if movement_smoothness < 0.3:
            is_suspicious = True
        
        # 频繁点头或摇头
        if nod_frequency > 2.0 or shake_frequency > 2.0:
            is_suspicious = True
        
        return {
            "nod_frequency": float(nod_frequency),
            "shake_frequency": float(shake_frequency),
            "tilt_frequency": float(tilt_frequency),
            "x_amplitude": float(x_amplitude),
            "y_amplitude": float(y_amplitude),
            "z_amplitude": float(z_amplitude),
            "movement_smoothness": float(movement_smoothness),
            "is_stiff": is_stiff,
            "rotation_x": float(head_pose[0]),
            "rotation_y": float(head_pose[1]),
            "rotation_z": float(head_pose[2]),
            "rotation_history": [[float(x), float(y), float(z)] for x, y, z in list(self.head_rotation_history)],
            "is_suspicious": is_suspicious
        }
