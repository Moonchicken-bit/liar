"""
面部表情与头部运动分析模块 - 增强版3D面罩
分析微表情、面部动作单元(AU)和头部姿态
"""

import numpy as np
from collections import deque
import time
from typing import Dict, List, Tuple
import config
import cv2
import mediapipe as mp


class FacialAnalyzer:
    """面部表情分析器 - 增强版3D面罩"""
    
    def __init__(self):
        """初始化面部分析器"""
        # 初始化MediaPipe Face Mesh
        self.face_mesh = mp.solutions.face_mesh
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        self.face_mesh_solution = self.face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=False,  # 禁用虹膜追踪以提升性能
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7
        )
        
        # 嘴部特征历史
        self.mouth_metrics_history = deque(maxlen=config.BUFFER_SIZE)
        
        # 微表情检测
        self.micro_expression_events = deque(maxlen=100)
        
        # 面部动作单元(AU)历史
        self.au_history = {
            'AU4': deque(maxlen=config.BUFFER_SIZE),
            'AU12': deque(maxlen=config.BUFFER_SIZE),
            'AU14': deque(maxlen=config.BUFFER_SIZE),
            'AU15': deque(maxlen=config.BUFFER_SIZE),
            'AU23': deque(maxlen=config.BUFFER_SIZE),
        }
        
        # 头部姿态历史
        self.head_pose_history = deque(maxlen=config.BUFFER_SIZE)
        self.head_movement_events = {
            'nod': deque(maxlen=50),
            'shake': deque(maxlen=50)
        }
        
        # 基线值
        self.baseline_mouth_height = None
        self.baseline_mouth_width = None
        self.baseline_eyebrow_distance = None
        
        # 时间追踪
        self.last_head_yaw = None
        self.last_head_pitch = None
        self.start_time = time.time()
        self.last_update_time = time.time()
        
        # MediaPipe索引
        self.MOUTH_INDICES = [61, 291, 0, 17, 146, 91, 181, 84, 314, 405, 321, 375]
        self.LEFT_EYEBROW_INDICES = [70, 63, 105, 66, 107]
        self.RIGHT_EYEBROW_INDICES = [300, 293, 334, 296, 336]
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """处理单帧图像并分析面部表情"""
        try:
            # 转换为RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # MediaPipe处理
            results = self.face_mesh_solution.process(rgb_frame)
            
            # 调试：检测状态
            if not hasattr(self, '_face_detect_count'):
                self._face_detect_count = 0
                self._face_detected_count = 0
            self._face_detect_count += 1
            
            if results.multi_face_landmarks:
                self._face_detected_count += 1
                face_landmarks = results.multi_face_landmarks[0]
                
                # 提取3D坐标
                landmarks_3d = np.array([[lm.x, lm.y, lm.z] 
                                        for lm in face_landmarks.landmark])
                
                # 绘制增强的3D面罩
                self.draw_enhanced_face_mask(frame, face_landmarks)
                
                # 分析面部特征
                self.analyze_facial_features(landmarks_3d, frame.shape)
                
                # 调试输出
                if self._face_detect_count <= 5 or self._face_detect_count % 30 == 0:
                    print(f"[面部分析器] 第{self._face_detect_count}帧，检测到面部 ({self._face_detected_count}/{self._face_detect_count})")
                    print(f"  AU历史记录长度:")
                    for au_name, au_queue in self.au_history.items():
                        print(f"    {au_name}: {len(au_queue)} 项")
                        if len(au_queue) > 0:
                            print(f"      最新值: {au_queue[-1]['value']:.3f}")
            else:
                # 未检测到面部
                if self._face_detect_count <= 5 or self._face_detect_count % 30 == 0:
                    print(f"[面部分析器] 第{self._face_detect_count}帧，未检测到面部！")
            
            return frame, self.get_current_metrics()
            
        except Exception as e:
            print(f"面部分析错误: {e}")
            import traceback
            traceback.print_exc()
            return frame, self.get_current_metrics()
    
    def draw_enhanced_face_mask(self, frame: np.ndarray, face_landmarks):
        """绘制增强的3D面罩 - 更复杂高级的效果"""
        try:
            # 1. 绘制完整的面部网格（细密网格）
            self.mp_drawing.draw_landmarks(
                frame,
                face_landmarks,
                self.face_mesh.FACEMESH_TESSELATION,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(
                    color=(255, 255, 255),  # 白色
                    thickness=1,
                    circle_radius=0
                )
            )
            
            # 2. 绘制面部轮廓（加粗）
            self.mp_drawing.draw_landmarks(
                frame,
                face_landmarks,
                self.face_mesh.FACEMESH_CONTOURS,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(
                    color=(255, 255, 255),  # 白色
                    thickness=2,
                    circle_radius=0
                )
            )
            
            # 3. 绘制左眼细节
            self.mp_drawing.draw_landmarks(
                frame,
                face_landmarks,
                self.face_mesh.FACEMESH_LEFT_EYE,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(
                    color=(255, 255, 255),  # 白色
                    thickness=2,
                    circle_radius=1
                )
            )
            
            # 4. 绘制右眼细节
            self.mp_drawing.draw_landmarks(
                frame,
                face_landmarks,
                self.face_mesh.FACEMESH_RIGHT_EYE,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(
                    color=(255, 255, 255),  # 白色
                    thickness=2,
                    circle_radius=1
                )
            )
            
            # 5. 绘制虹膜
            self.mp_drawing.draw_landmarks(
                frame,
                face_landmarks,
                self.face_mesh.FACEMESH_IRISES,
                landmark_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(
                    color=(255, 255, 255),  # 白色
                    thickness=1,
                    circle_radius=2
                ),
                connection_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(
                    color=(255, 255, 255),  # 白色
                    thickness=2,
                    circle_radius=0
                )
            )
            
            # 6. 绘制嘴唇
            self.mp_drawing.draw_landmarks(
                frame,
                face_landmarks,
                self.face_mesh.FACEMESH_LIPS,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(
                    color=(255, 255, 255),  # 白色
                    thickness=2,
                    circle_radius=1
                )
            )
            
            # 7. 绘制眉毛区域
            self.mp_drawing.draw_landmarks(
                frame,
                face_landmarks,
                self.face_mesh.FACEMESH_LEFT_EYEBROW,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(
                    color=(255, 255, 255),  # 白色
                    thickness=2,
                    circle_radius=1
                )
            )
            
            self.mp_drawing.draw_landmarks(
                frame,
                face_landmarks,
                self.face_mesh.FACEMESH_RIGHT_EYEBROW,
                landmark_drawing_spec=None,
                connection_drawing_spec=mp.solutions.drawing_styles.DrawingSpec(
                    color=(255, 255, 255),  # 白色
                    thickness=2,
                    circle_radius=1
                )
            )
            
            # 8. 在关键点上绘制白色圆点
            h, w = frame.shape[:2]
            for i, landmark in enumerate(face_landmarks.landmark):
                # 选择性绘制关键点
                if i in [1, 33, 61, 199, 263, 291]:  # 鼻尖、眼角、嘴角
                    x = int(landmark.x * w)
                    y = int(landmark.y * h)
                    cv2.circle(frame, (x, y), 3, (255, 255, 255), -1)  # 白色圆点
                    cv2.circle(frame, (x, y), 4, (255, 255, 255), 1)     # 白色边框
            
        except Exception as e:
            print(f"绘制增强3D面罩错误: {e}")
    
    def analyze_facial_features(self, landmarks_3d: np.ndarray, frame_shape: Tuple):
        """分析面部特征"""
        try:
            current_time = time.time()
            
            # 提取嘴部标记点
            mouth_landmarks = landmarks_3d[self.MOUTH_INDICES]
            mouth_height, mouth_width = self.calculate_mouth_aspect_ratio(mouth_landmarks)
            
            # 初始化基线
            if self.baseline_mouth_height is None and mouth_height > 0:
                self.baseline_mouth_height = mouth_height
                self.baseline_mouth_width = mouth_width
            
            # 记录嘴部指标
            self.mouth_metrics_history.append({
                'timestamp': current_time,
                'height': mouth_height,
                'width': mouth_width,
                'action': 'neutral',
                'intensity': 0.0
            })
            
            # 提取眉毛标记点
            left_eyebrow = landmarks_3d[self.LEFT_EYEBROW_INDICES]
            right_eyebrow = landmarks_3d[self.RIGHT_EYEBROW_INDICES]
            
            # 计算眉间距离
            eyebrow_distance = np.linalg.norm(left_eyebrow[0] - right_eyebrow[0])
            if self.baseline_eyebrow_distance is None:
                self.baseline_eyebrow_distance = eyebrow_distance
            
            # 计算面部动作单元
            self.estimate_action_units(landmarks_3d, mouth_height, mouth_width, eyebrow_distance)
            
            # 计算头部姿态
            self.calculate_head_pose(landmarks_3d, frame_shape)
            
        except Exception as e:
            print(f"分析面部特征错误: {e}")
    
    def calculate_mouth_aspect_ratio(self, mouth_landmarks: np.ndarray) -> Tuple[float, float]:
        """计算嘴部纵横比"""
        if len(mouth_landmarks) < 12:
            return 0.0, 0.0
        
        upper_lip = mouth_landmarks[2:5]
        lower_lip = mouth_landmarks[8:11]
        
        vertical_distances = []
        for up, low in zip(upper_lip, lower_lip):
            vertical_distances.append(np.linalg.norm(up - low))
        
        mouth_height = np.mean(vertical_distances)
        
        left_corner = mouth_landmarks[0]
        right_corner = mouth_landmarks[6]
        mouth_width = np.linalg.norm(left_corner - right_corner)
        
        return mouth_height, mouth_width
    
    def estimate_action_units(self, face_landmarks: np.ndarray, 
                             mouth_height: float, mouth_width: float,
                             eyebrow_distance: float):
        """估算面部动作单元"""
        current_time = time.time()
        
        # AU4: 眉毛皱起（眉头紧锁）
        au4_intensity = 0.0
        if self.baseline_eyebrow_distance and self.baseline_eyebrow_distance > 0:
            distance_ratio = eyebrow_distance / self.baseline_eyebrow_distance
            if distance_ratio < 0.98:
                au4_intensity = (1.0 - distance_ratio) * 12.0
        
        # AU12: 嘴角上扬（微笑）- 通过嘴角高度判断
        au12_intensity = 0.0
        if len(self.mouth_metrics_history) > 0 and self.baseline_mouth_height and self.baseline_mouth_height > 0:
            # 嘴部上扬检测
            height_ratio = mouth_height / self.baseline_mouth_height
            if height_ratio > 1.02:  # 嘴部张开可能是微笑
                au12_intensity = (height_ratio - 1.0) * 3.0
        
        # AU14: 嘴角收紧 - 通过嘴宽判断
        au14_intensity = 0.0
        if self.baseline_mouth_width and self.baseline_mouth_width > 0:
            width_ratio = mouth_width / self.baseline_mouth_width
            if width_ratio < 0.98:
                au14_intensity = (1.0 - width_ratio) * 10.0
        
        # AU15: 嘴角下拉（负面情绪）- 通过嘴部高度和宽度判断
        au15_intensity = 0.0
        if self.baseline_mouth_height and self.baseline_mouth_height > 0:
            height_ratio = mouth_height / self.baseline_mouth_height
            if height_ratio < 0.95 and mouth_width < self.baseline_mouth_width * 0.98:
                au15_intensity = (1.0 - height_ratio) * 5.0
        
        # AU23: 嘴唇紧抿
        au23_intensity = 0.0
        if self.baseline_mouth_height and self.baseline_mouth_height > 0:
            height_ratio = mouth_height / self.baseline_mouth_height
            if height_ratio < 0.92:
                au23_intensity = (1.0 - height_ratio) * 8.0
        
        # 记录AU历史
        self.au_history['AU4'].append({'timestamp': current_time, 'value': min(1.0, au4_intensity)})
        self.au_history['AU12'].append({'timestamp': current_time, 'value': min(1.0, au12_intensity)})
        self.au_history['AU14'].append({'timestamp': current_time, 'value': min(1.0, au14_intensity)})
        self.au_history['AU15'].append({'timestamp': current_time, 'value': min(1.0, au15_intensity)})
        self.au_history['AU23'].append({'timestamp': current_time, 'value': min(1.0, au23_intensity)})
    
    def calculate_head_pose(self, face_landmarks: np.ndarray, frame_shape: Tuple):
        """计算头部姿态"""
        try:
            # 3D模型点
            model_points = np.array([
                (0.0, 0.0, 0.0),
                (0.0, -330.0, -65.0),
                (-225.0, 170.0, -135.0),
                (225.0, 170.0, -135.0),
                (-150.0, -150.0, -125.0),
                (150.0, -150.0, -125.0)
            ], dtype=np.float64)
            
            height, width = frame_shape[:2]
            
            image_points = np.array([
                (face_landmarks[1][0] * width, face_landmarks[1][1] * height),
                (face_landmarks[152][0] * width, face_landmarks[152][1] * height),
                (face_landmarks[33][0] * width, face_landmarks[33][1] * height),
                (face_landmarks[263][0] * width, face_landmarks[263][1] * height),
                (face_landmarks[61][0] * width, face_landmarks[61][1] * height),
                (face_landmarks[291][0] * width, face_landmarks[291][1] * height)
            ], dtype=np.float64)
            
            focal_length = width
            center = (width / 2, height / 2)
            camera_matrix = np.array([
                [focal_length, 0, center[0]],
                [0, focal_length, center[1]],
                [0, 0, 1]
            ], dtype=np.float64)
            
            dist_coeffs = np.zeros((4, 1))
            
            success, rotation_vector, translation_vector = cv2.solvePnP(
                model_points, image_points, camera_matrix, dist_coeffs,
                flags=cv2.SOLVEPNP_ITERATIVE
            )
            
            if success:
                rotation_matrix, _ = cv2.Rodrigues(rotation_vector)
                
                sy = np.sqrt(rotation_matrix[0, 0] ** 2 + rotation_matrix[1, 0] ** 2)
                singular = sy < 1e-6
                
                if not singular:
                    pitch = np.arctan2(rotation_matrix[2, 1], rotation_matrix[2, 2])
                    yaw = np.arctan2(-rotation_matrix[2, 0], sy)
                    roll = np.arctan2(rotation_matrix[1, 0], rotation_matrix[0, 0])
                else:
                    pitch = np.arctan2(-rotation_matrix[1, 2], rotation_matrix[1, 1])
                    yaw = np.arctan2(-rotation_matrix[2, 0], sy)
                    roll = 0
                
                pitch = np.degrees(pitch)
                yaw = np.degrees(yaw)
                roll = np.degrees(roll)
                
                current_time = time.time()
                
                # 检测点头和摇头
                if self.last_head_pitch is not None and self.last_head_yaw is not None:
                    # 点头：俯仰角显著变化
                    pitch_change = abs(pitch - self.last_head_pitch)
                    if pitch_change > 8:  # 超过8度认为是点头
                        self.head_movement_events['nod'].append(current_time)
                    
                    # 摇头：偏航角显著变化
                    yaw_change = abs(yaw - self.last_head_yaw)
                    if yaw_change > 8:  # 超过8度认为是摇头
                        self.head_movement_events['shake'].append(current_time)
                
                self.last_head_pitch = pitch
                self.last_head_yaw = yaw
                
                # 记录历史
                self.head_pose_history.append({
                    'timestamp': current_time,
                    'pitch': pitch,
                    'yaw': yaw,
                    'roll': roll
                })
        except Exception as e:
            print(f"计算头部姿态错误: {e}")
    
    def get_current_metrics(self) -> Dict:
        """获取当前面部分析指标"""
        # 获取最新的嘴部数据
        mouth_data = {'height': 0, 'width': 0, 'action': 'neutral', 'intensity': 0}
        if len(self.mouth_metrics_history) > 0:
            latest = self.mouth_metrics_history[-1]
            mouth_data = {
                'height': latest['height'],
                'width': latest['width'],
                'action': latest['action'],
                'intensity': latest['intensity']
            }
        
        # 获取最新的AU值
        au_values = {}
        for au_name in self.au_history.keys():
            if len(self.au_history[au_name]) > 0:
                au_values[au_name] = self.au_history[au_name][-1]['value']
            else:
                au_values[au_name] = 0.0
        
        # 获取头部姿态
        head_pose = {'pitch': 0, 'yaw': 0, 'roll': 0}
        if len(self.head_pose_history) > 0:
            latest_pose = self.head_pose_history[-1]
            head_pose = {
                'pitch': latest_pose['pitch'],
                'yaw': latest_pose['yaw'],
                'roll': latest_pose['roll']
            }
        
        # 头部运动频率 - 修复：实际计算频率
        nod_frequency = self.calculate_head_movement_frequency('nod')
        shake_frequency = self.calculate_head_movement_frequency('shake')
        
        # 计算异常分数
        abnormality_score = self.calculate_facial_abnormality(au_values)
        
        return {
            'action_units': au_values,
            'mouth': mouth_data,
            'head_pose': head_pose,
            'nod_frequency': nod_frequency,
            'shake_frequency': shake_frequency,
            'abnormality_score': abnormality_score
        }
    
    def calculate_head_movement_frequency(self, movement_type: str) -> float:
        """
        计算头部运动频率
        
        Args:
            movement_type: 'nod' (点头) 或 'shake' (摇头)
            
        Returns:
            float: 频率（次/分钟）
        """
        current_time = time.time()
        
        # 统计最近60秒内的动作
        if movement_type in self.head_movement_events:
            count = len([t for t in self.head_movement_events[movement_type] 
                        if current_time - t <= 60])
            return count  # 已经是次/分钟
        
        return 0.0
    
    def calculate_facial_abnormality(self, au_values: Dict) -> float:
        """计算面部异常度"""
        abnormality = 0.0
        
        # AU4, AU14, AU15, AU23 激活表示压力/负面情绪
        if au_values.get('AU4', 0) > 0.3:
            abnormality += 0.2
        if au_values.get('AU23', 0) > 0.3:
            abnormality += 0.2
        
        return min(abnormality, 1.0)
    
    def reset(self):
        """重置分析器"""
        self.mouth_metrics_history.clear()
        self.micro_expression_events.clear()
        for au_name in self.au_history:
            self.au_history[au_name].clear()
        self.head_pose_history.clear()
        for event_type in self.head_movement_events:
            self.head_movement_events[event_type].clear()
        self.baseline_mouth_height = None
        self.baseline_mouth_width = None
        self.baseline_eyebrow_distance = None
        self.last_head_yaw = None
        self.last_head_pitch = None
        self.start_time = time.time()
        self.last_update_time = time.time()

