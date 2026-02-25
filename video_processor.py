"""
视频流处理模块
使用MediaPipe进行面部标记点检测和追踪
支持Intel RealSense D435深度摄像头
"""

import cv2
import mediapipe as mp
import numpy as np
from typing import Optional, Tuple, Dict
import config

# 尝试导入RealSense库
try:
    import pyrealsense2 as rs
    REALSENSE_AVAILABLE = True
except ImportError:
    REALSENSE_AVAILABLE = False
    print("警告: pyrealsense2库未安装，将使用默认摄像头")


class VideoProcessor:
    """
    视频流处理类
    负责捕获摄像头数据并使用MediaPipe进行面部检测
    支持Intel RealSense D435深度摄像头
    """
    
    def __init__(self):
        """初始化视频处理器"""
        # 判断使用哪种摄像头
        self.camera_type = config.CAMERA_TYPE
        self.use_realsense = (self.camera_type == 'realsense' and REALSENSE_AVAILABLE)
        
        if self.use_realsense:
            print("正在初始化Intel RealSense D435摄像头...")
            self._init_realsense()
            self.cap = None  # RealSense不使用OpenCV的VideoCapture
        else:
            print("正在初始化默认摄像头...")
            self._init_default_camera()
            self.pipeline = None
            self.align = None
        
        # 初始化MediaPipe Face Mesh
        # MediaPipe提供468个面部标记点，是实时面部分析的标准工具
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,  # 启用虹膜标记点（用于眼动追踪）
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # 当前帧和面部标记点
        self.current_frame = None
        self.current_landmarks = None
        self.current_depth_frame = None  # 存储深度信息（仅RealSense）
        
        # 画中画设置
        self.enable_pip = True
        self.pip_size = (200, 150)  # 小窗口尺寸
        self.pip_position = (10, 10)  # 小窗口位置
        
        # 面部网格特定索引
        # 参考MediaPipe Face Mesh文档
        self.LEFT_EYE_INDICES = [33, 160, 158, 133, 153, 144]
        self.RIGHT_EYE_INDICES = [362, 385, 387, 263, 373, 380]
        self.LEFT_IRIS_INDICES = [468, 469, 470, 471, 472]
        self.RIGHT_IRIS_INDICES = [473, 474, 475, 476, 477]
        self.MOUTH_INDICES = [61, 291, 0, 17, 146, 91, 181, 84, 314, 405, 321, 375]
        
        # 眉毛区域（用于AU4检测）
        self.LEFT_EYEBROW_INDICES = [70, 63, 105, 66, 107]
        self.RIGHT_EYEBROW_INDICES = [300, 293, 334, 296, 336]
    
    def _init_default_camera(self):
        """初始化默认摄像头"""
        try:
            self.cap = cv2.VideoCapture(config.CAMERA_INDEX)
            if self.cap is None or not self.cap.isOpened():
                raise Exception(f"无法打开摄像头索引 {config.CAMERA_INDEX}")
            
            # 尝试设置分辨率（可能不支持，但不影响使用）
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.VIDEO_WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.VIDEO_HEIGHT)
            self.cap.set(cv2.CAP_PROP_FPS, config.FPS)
            
            # 验证是否能读取帧
            ret, test_frame = self.cap.read()
            if not ret or test_frame is None:
                raise Exception("摄像头打开但无法读取帧")
            
            actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            print(f"[OK] 默认摄像头初始化成功 ({actual_width}x{actual_height})")
        except Exception as e:
            print(f"[ERROR] 默认摄像头初始化失败: {e}")
            if self.cap:
                self.cap.release()
            self.cap = None
            raise
    
    def _init_realsense(self):
        """初始化Intel RealSense D435摄像头"""
        try:
            # 创建管道
            self.pipeline = rs.pipeline()
            self.config_rs = rs.config()
            
            # 配置RGB流
            self.config_rs.enable_stream(
                rs.stream.color,
                config.REALSENSE_WIDTH,
                config.REALSENSE_HEIGHT,
                rs.format.bgr8,
                config.REALSENSE_FPS
            )
            
            # 如果启用深度，配置深度流
            if config.REALSENSE_ENABLE_DEPTH:
                self.config_rs.enable_stream(
                    rs.stream.depth,
                    config.REALSENSE_WIDTH,
                    config.REALSENSE_HEIGHT,
                    rs.format.z16,
                    config.REALSENSE_FPS
                )
                # 创建对齐对象（将深度对齐到RGB）
                self.align = rs.align(rs.stream.color)
            else:
                self.align = None
            
            # 启动管道
            print("正在启动RealSense管道...")
            pipeline_profile = self.pipeline.start(self.config_rs)
            
            # 获取设备信息
            device = pipeline_profile.get_device()
            device_name = device.get_info(rs.camera_info.name)
            device_serial = device.get_info(rs.camera_info.serial_number)
            
            print(f"[OK] Intel RealSense摄像头初始化成功")
            print(f"  设备型号: {device_name}")
            print(f"  序列号: {device_serial}")
            print(f"  分辨率: {config.REALSENSE_WIDTH}x{config.REALSENSE_HEIGHT} @ {config.REALSENSE_FPS}fps")
            print(f"  深度数据: {'已启用' if config.REALSENSE_ENABLE_DEPTH else '未启用'}")
            
            # 预热摄像头（跳过前几帧，允许失败）
            print("正在预热RealSense摄像头...")
            success_count = 0
            for i in range(30):
                try:
                    self.pipeline.wait_for_frames(timeout_ms=2000)
                    success_count += 1
                except Exception as e:
                    if i < 5:
                        print(f"  预热帧{i+1}失败（正常现象）")
            
            if success_count < 10:
                raise Exception(f"预热失败，仅成功{success_count}/30帧")
            
            print(f"[OK] RealSense摄像头预热完成 ({success_count}/30帧成功)")
            
        except Exception as e:
            print(f"[ERROR] RealSense初始化失败: {e}")
            import traceback
            traceback.print_exc()
            print("[INFO] 自动回退到默认摄像头...")
            self.use_realsense = False
            # 清理RealSense资源
            if hasattr(self, 'pipeline') and self.pipeline:
                try:
                    self.pipeline.stop()
                    print("  已停止RealSense管道")
                except Exception as stop_error:
                    print(f"  停止RealSense管道时出错: {stop_error}")
            self.pipeline = None
            self.align = None
            # 初始化默认摄像头
            print("  正在初始化默认摄像头...")
            try:
                self._init_default_camera()
                if self.cap and self.cap.isOpened():
                    print("  [OK] 已成功回退到默认摄像头")
                else:
                    raise Exception("默认摄像头打开失败")
            except Exception as fallback_error:
                print(f"  [ERROR] 回退到默认摄像头也失败: {fallback_error}")
                # 确保cap属性存在，即使失败
                if not hasattr(self, 'cap') or self.cap is None:
                    self.cap = None
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """
        读取一帧视频
        支持RealSense D435和默认摄像头
        
        Returns:
            Tuple[bool, Optional[np.ndarray]]: (是否成功, RGB格式的图像帧)
        """
        try:
            if self.use_realsense and hasattr(self, 'pipeline') and self.pipeline:
                return self._read_realsense_frame()
            elif hasattr(self, 'cap') and self.cap:
                return self._read_default_frame()
            else:
                # 没有可用的摄像头
                return False, None
        except Exception as e:
            if not hasattr(self, '_read_error_logged'):
                print(f"读取帧错误: {e}")
                self._read_error_logged = True
            return False, None
    
    def _read_default_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """从默认摄像头读取帧"""
        if not self.cap or not self.cap.isOpened():
            return False, None
        try:
            ret, frame = self.cap.read()
            if ret and frame is not None:
                # 转换为RGB（MediaPipe需要RGB格式）
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.current_frame = frame
            return ret, frame
        except Exception as e:
            if not hasattr(self, '_default_read_error_logged'):
                print(f"[ERROR] 读取默认摄像头帧失败: {e}")
                self._default_read_error_logged = True
            return False, None
    
    def _read_realsense_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """从RealSense摄像头读取帧"""
        try:
            # 等待新的一帧（缩短超时时间以提高响应速度）
            frames = self.pipeline.wait_for_frames(timeout_ms=2000)
            
            # 如果启用了深度对齐
            if self.align:
                frames = self.align.process(frames)
            
            # 获取RGB帧
            color_frame = frames.get_color_frame()
            if not color_frame:
                print("警告: RealSense未返回颜色帧")
                return False, None
            
            # 转换为numpy数组
            frame = np.asanyarray(color_frame.get_data())
            
            # 转换为RGB格式（RealSense输出BGR）
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # 存储深度帧（如果可用）
            if config.REALSENSE_ENABLE_DEPTH:
                depth_frame = frames.get_depth_frame()
                if depth_frame:
                    self.current_depth_frame = np.asanyarray(depth_frame.get_data())
            
            self.current_frame = frame
            return True, frame
            
        except Exception as e:
            # 只在第一次错误时打印详细信息
            if not hasattr(self, '_frame_error_logged'):
                print(f"读取RealSense帧错误: {e}")
                self._frame_error_logged = True
            return False, None
    
    def get_depth_at_point(self, x: int, y: int) -> Optional[float]:
        """
        获取指定点的深度值（仅RealSense可用）
        
        Args:
            x: 图像x坐标
            y: 图像y坐标
            
        Returns:
            float: 深度值（米），如果不可用则返回None
        """
        if self.use_realsense and self.current_depth_frame is not None:
            try:
                if 0 <= y < self.current_depth_frame.shape[0] and 0 <= x < self.current_depth_frame.shape[1]:
                    depth = self.current_depth_frame[y, x] * 0.001  # 转换为米
                    return depth
            except Exception as e:
                print(f"获取深度值错误: {e}")
        return None
    
    def process_frame(self, frame: np.ndarray) -> Dict:
        """
        处理单帧图像，提取面部标记点
        
        Args:
            frame: RGB格式的图像帧
            
        Returns:
            Dict: 包含面部标记点和相关信息的字典
        """
        results = self.face_mesh.process(frame)
        
        output = {
            'has_face': False,
            'landmarks': None,
            'landmarks_3d': None,
            'frame_shape': frame.shape
        }
        
        if results.multi_face_landmarks:
            output['has_face'] = True
            face_landmarks = results.multi_face_landmarks[0]
            output['landmarks'] = face_landmarks
            
            # 提取3D坐标（包含深度信息）
            landmarks_3d = []
            for landmark in face_landmarks.landmark:
                landmarks_3d.append([landmark.x, landmark.y, landmark.z])
            output['landmarks_3d'] = np.array(landmarks_3d)
            
            self.current_landmarks = output['landmarks_3d']
        
        return output
    
    def get_eye_landmarks(self, landmarks_3d: np.ndarray) -> Dict:
        """
        提取眼部标记点
        
        Args:
            landmarks_3d: 3D面部标记点数组
            
        Returns:
            Dict: 包含左右眼标记点的字典
        """
        return {
            'left_eye': landmarks_3d[self.LEFT_EYE_INDICES],
            'right_eye': landmarks_3d[self.RIGHT_EYE_INDICES],
            'left_iris': landmarks_3d[self.LEFT_IRIS_INDICES],
            'right_iris': landmarks_3d[self.RIGHT_IRIS_INDICES]
        }
    
    def get_mouth_landmarks(self, landmarks_3d: np.ndarray) -> np.ndarray:
        """
        提取嘴部标记点
        
        Args:
            landmarks_3d: 3D面部标记点数组
            
        Returns:
            np.ndarray: 嘴部标记点
        """
        return landmarks_3d[self.MOUTH_INDICES]
    
    def get_eyebrow_landmarks(self, landmarks_3d: np.ndarray) -> Dict:
        """
        提取眉毛标记点
        
        Args:
            landmarks_3d: 3D面部标记点数组
            
        Returns:
            Dict: 包含左右眉毛标记点的字典
        """
        return {
            'left_eyebrow': landmarks_3d[self.LEFT_EYEBROW_INDICES],
            'right_eyebrow': landmarks_3d[self.RIGHT_EYEBROW_INDICES]
        }
    
    def draw_landmarks(self, frame: np.ndarray, landmarks) -> np.ndarray:
        """
        在图像上绘制面部标记点
        
        Args:
            frame: RGB图像帧
            landmarks: MediaPipe面部标记点
            
        Returns:
            np.ndarray: 绘制了标记点的图像
        """
        annotated_frame = frame.copy()
        
        # 绘制面部网格
        self.mp_drawing.draw_landmarks(
            image=annotated_frame,
            landmark_list=landmarks,
            connections=self.mp_face_mesh.FACEMESH_TESSELATION,
            landmark_drawing_spec=None,
            connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_tesselation_style()
        )
        
        # 绘制眼部轮廓
        self.mp_drawing.draw_landmarks(
            image=annotated_frame,
            landmark_list=landmarks,
            connections=self.mp_face_mesh.FACEMESH_CONTOURS,
            landmark_drawing_spec=None,
            connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_contours_style()
        )
        
        # 绘制虹膜
        self.mp_drawing.draw_landmarks(
            image=annotated_frame,
            landmark_list=landmarks,
            connections=self.mp_face_mesh.FACEMESH_IRISES,
            landmark_drawing_spec=None,
            connection_drawing_spec=self.mp_drawing_styles.get_default_face_mesh_iris_connections_style()
        )
        
        return annotated_frame
    
    def create_pip_frame(self, main_frame: np.ndarray, overlay_frame: np.ndarray) -> np.ndarray:
        """
        创建画中画帧
        
        Args:
            main_frame: 主画面（无标记点）
            overlay_frame: 覆盖画面（带标记点）
            
        Returns:
            np.ndarray: 画中画帧
        """
        if not self.enable_pip:
            return main_frame
        
        # 创建主画面副本
        pip_frame = main_frame.copy()
        
        # 调整覆盖画面大小
        overlay_resized = cv2.resize(overlay_frame, self.pip_size)
        
        # 创建小窗口的边框
        border_color = (0, 255, 0)  # 绿色边框
        border_thickness = 2
        
        # 在指定位置放置小窗口
        x, y = self.pip_position
        w, h = self.pip_size
        
        # 确保不超出边界
        if x + w <= pip_frame.shape[1] and y + h <= pip_frame.shape[0]:
            # 添加边框
            cv2.rectangle(pip_frame, (x-1, y-1), (x+w+1, y+h+1), border_color, border_thickness)
            
            # 放置小窗口
            pip_frame[y:y+h, x:x+w] = overlay_resized
            
            # 添加标签
            label = "分析视图"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
            label_x = x + (w - label_size[0]) // 2
            label_y = y - 5
            
            if label_y > 0:
                cv2.putText(pip_frame, label, (label_x, label_y), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, border_color, 1)
        
        return pip_frame
    
    def set_pip_enabled(self, enabled: bool):
        """设置画中画开关"""
        self.enable_pip = enabled
    
    def set_pip_size(self, width: int, height: int):
        """设置画中画尺寸"""
        self.pip_size = (width, height)
    
    def set_pip_position(self, x: int, y: int):
        """设置画中画位置"""
        self.pip_position = (x, y)
    
    def release(self):
        """释放资源"""
        if self.use_realsense and self.pipeline:
            try:
                self.pipeline.stop()
                print("RealSense管道已关闭")
            except Exception as e:
                print(f"关闭RealSense管道错误: {e}")
        elif self.cap:
            self.cap.release()
            print("默认摄像头已释放")
        
        if self.face_mesh:
            self.face_mesh.close()
            print("MediaPipe FaceMesh已关闭")

