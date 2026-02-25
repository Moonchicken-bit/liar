"""
视频文件分析器
支持上传视频文件进行离线分析
"""

import cv2
import numpy as np
import time
from typing import Dict, List, Tuple, Optional
from collections import deque

import config
from video_processor import VideoProcessor
from eye_analyzer import EyeAnalyzer
from facial_analyzer import FacialAnalyzer
from audio_analyzer import AudioAnalyzer
from body_pose_analyzer import BodyPoseAnalyzer
from judgment_model import JudgmentModel
from heart_rate_analyzer import HeartRateAnalyzer


class VideoAnalyzer:
    """视频文件分析器"""
    
    def __init__(self):
        """初始化视频分析器"""
        self.video_path = None
        self.video_cap = None
        self.fps = 30.0
        self.total_frames = 0
        self.duration = 0.0  # 视频时长（秒）
        self.current_frame_index = 0
        
        # 初始化分析器
        try:
            print("[视频分析] 正在初始化分析器...")
            self.eye_analyzer = EyeAnalyzer()
            self.facial_analyzer = FacialAnalyzer()
            self.audio_analyzer = AudioAnalyzer()
            self.body_analyzer = BodyPoseAnalyzer()
            self.heart_analyzer = HeartRateAnalyzer()
            self.judgment_model = JudgmentModel()
            print("[视频分析] 分析器初始化完成")
        except Exception as e:
            print(f"[视频分析] 初始化分析器失败: {e}")
            raise Exception(f"初始化分析器失败: {str(e)}") from e
        
        # 分析结果存储
        self.analysis_results = []  # 每帧的分析结果
        self.timeline_events = []  # 时间轴事件（异常事件）
        
        # 视频处理器（用于MediaPipe）
        self.video_processor = None
        
    def load_video(self, video_path: str) -> bool:
        """
        加载视频文件
        
        Args:
            video_path: 视频文件路径
            
        Returns:
            bool: 加载成功返回True
        """
        try:
            self.video_path = video_path
            self.video_cap = cv2.VideoCapture(video_path)
            
            if not self.video_cap.isOpened():
                print(f"[视频分析] 无法打开视频文件: {video_path}")
                return False
            
            # 获取视频属性
            self.fps = self.video_cap.get(cv2.CAP_PROP_FPS)
            self.total_frames = int(self.video_cap.get(cv2.CAP_PROP_FRAME_COUNT))
            self.duration = self.total_frames / self.fps if self.fps > 0 else 0
            
            print(f"[视频分析] 视频加载成功:")
            print(f"  路径: {video_path}")
            print(f"  帧率: {self.fps:.2f} FPS")
            print(f"  总帧数: {self.total_frames}")
            print(f"  时长: {self.duration:.2f} 秒")
            
            # 初始化视频处理器（用于MediaPipe）
            self.video_processor = VideoProcessor()
            # 注意：这里不初始化摄像头，只用于MediaPipe处理
            
            return True
            
        except Exception as e:
            print(f"[视频分析] 加载视频失败: {e}")
            return False
    
    def get_frame(self, frame_index: int) -> Optional[np.ndarray]:
        """
        获取指定帧
        
        Args:
            frame_index: 帧索引（0-based）
            
        Returns:
            Optional[np.ndarray]: 帧图像，失败返回None
        """
        if not self.video_cap or not self.video_cap.isOpened():
            return None
        
        if frame_index < 0 or frame_index >= self.total_frames:
            return None
        
        # 设置帧位置
        self.video_cap.set(cv2.CAP_PROP_POS_FRAMES, frame_index)
        ret, frame = self.video_cap.read()
        
        if ret:
            self.current_frame_index = frame_index
            return frame
        return None
    
    def get_current_frame(self) -> Optional[np.ndarray]:
        """获取当前帧"""
        return self.get_frame(self.current_frame_index)
    
    def get_frame_time(self, frame_index: int) -> float:
        """
        获取帧对应的时间（秒）
        
        Args:
            frame_index: 帧索引
            
        Returns:
            float: 时间（秒）
        """
        return frame_index / self.fps if self.fps > 0 else 0
    
    def analyze_frame(self, frame: np.ndarray, frame_index: int) -> Dict:
        """
        分析单帧
        
        Args:
            frame: 视频帧
            frame_index: 帧索引
            
        Returns:
            Dict: 分析结果
        """
        frame_time = self.get_frame_time(frame_index)
        
        # 使用MediaPipe处理
        # 注意：video_processor.process_frame() 返回字典
        if self.video_processor:
            # 确保帧是RGB格式
            if len(frame.shape) == 3 and frame.shape[2] == 3:
                # OpenCV读取的是BGR，需要转换为RGB
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            else:
                frame_rgb = frame
            
            results = self.video_processor.process_frame(frame_rgb)
        else:
            results = None
        
        # 眼部分析
        eye_metrics = {}
        if results and results.get('has_face') and results.get('landmarks_3d') is not None:
            landmarks_3d = results['landmarks_3d']
            
            # 提取眼部关键点
            left_eye = landmarks_3d[self.eye_analyzer.LEFT_EYE_INDICES]
            right_eye = landmarks_3d[self.eye_analyzer.RIGHT_EYE_INDICES]
            
            # 检测眨眼
            self.eye_analyzer.detect_blink(left_eye, right_eye)
            
            # 获取眼部指标
            eye_metrics = self.eye_analyzer.get_current_metrics()
        
        # 面部分析
        facial_metrics = {}
        if results and results.get('has_face') and results.get('landmarks_3d') is not None:
            landmarks_3d = results['landmarks_3d']
            
            # 分析面部特征
            self.facial_analyzer.analyze_facial_features(landmarks_3d, frame.shape)
            facial_metrics = self.facial_analyzer.get_current_metrics()
        
        # 肢体分析（视频文件分析暂时跳过肢体分析，因为需要单独的pose模型）
        body_metrics = {}
        # 注意：process_frame返回的字典不包含pose信息，这需要单独的MediaPipe Pose模型
        
        # 心率分析（如果有面部）
        heart_metrics = {}
        if results and results.get('has_face'):
            try:
                self.heart_analyzer.process_frame(frame)
                heart_metrics = self.heart_analyzer.get_current_metrics()
            except Exception as e:
                # 心率分析可能失败，不影响其他分析
                pass
        
        # 综合研判
        judgment = self.judgment_model.update_judgment(
            eye_metrics, facial_metrics, {}, body_metrics, heart_metrics
        )
        
        # 存储分析结果
        result = {
            'frame_index': frame_index,
            'timestamp': frame_time,
            'eye_metrics': eye_metrics,
            'facial_metrics': facial_metrics,
            'body_metrics': body_metrics,
            'heart_metrics': heart_metrics,
            'judgment': judgment
        }
        
        self.analysis_results.append(result)
        
        # 检测异常事件
        self._detect_events(result)
        
        return result
    
    def _detect_events(self, result: Dict):
        """
        检测异常事件并添加到时间轴
        
        Args:
            result: 分析结果
        """
        timestamp = result['timestamp']
        events = []
        
        # 眼部异常事件
        eye_abn = result['eye_metrics'].get('abnormality_score', 0)
        if eye_abn > 0.5:
            events.append({
                'type': 'eye_abnormality',
                'timestamp': timestamp,
                'severity': 'high' if eye_abn > 0.7 else 'medium',
                'description': f'眼部异常 (评分: {eye_abn:.2f})'
            })
        
        # 面部微表情爆发
        facial_metrics = result['facial_metrics']
        aus = facial_metrics.get('action_units', {})
        if aus.get('AU4', 0) > 0.6:
            events.append({
                'type': 'micro_expression',
                'timestamp': timestamp,
                'severity': 'high',
                'description': f'眉头紧锁 (AU4: {aus["AU4"]:.2f})'
            })
        if aus.get('AU14', 0) > 0.6:
            events.append({
                'type': 'micro_expression',
                'timestamp': timestamp,
                'severity': 'high',
                'description': f'嘴角收紧 (AU14: {aus["AU14"]:.2f})'
            })
        
        # 语音停顿（如果有音频数据）
        # 注意：视频文件可能没有音频，这里先预留接口
        
        # 可信度骤降
        credibility = result['judgment'].get('credibility_score', 1.0)
        if credibility < 0.3:
            events.append({
                'type': 'credibility_drop',
                'timestamp': timestamp,
                'severity': 'high',
                'description': f'可信度骤降 ({credibility:.1%})'
            })
        
        # 添加到时间轴事件列表
        self.timeline_events.extend(events)
    
    def analyze_video(self, progress_callback=None) -> bool:
        """
        分析整个视频
        
        Args:
            progress_callback: 进度回调函数 callback(current_frame, total_frames)
            
        Returns:
            bool: 分析成功返回True
        """
        if not self.video_cap or not self.video_cap.isOpened():
            print("[视频分析] 视频未加载")
            return False
        
        print(f"[视频分析] 开始分析视频，总帧数: {self.total_frames}")
        
        try:
            # 重置到开始
            self.video_cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            self.analysis_results = []
            self.timeline_events = []
            
            frame_index = 0
            start_time = time.time()
            error_count = 0
            max_errors = 10  # 允许的最大连续错误数
            
            while True:
                try:
                    ret, frame = self.video_cap.read()
                    if not ret:
                        break
                    
                    # 分析当前帧
                    self.analyze_frame(frame, frame_index)
                    error_count = 0  # 重置错误计数
                    
                except Exception as e:
                    error_count += 1
                    print(f"[视频分析] 处理第{frame_index}帧时出错: {e}")
                    
                    if error_count >= max_errors:
                        print(f"[视频分析] 连续错误次数过多({error_count}次)，停止分析")
                        return False
                    
                    # 继续处理下一帧
                
                frame_index += 1
                
                # 更新进度
                if progress_callback:
                    try:
                        progress_callback(frame_index, self.total_frames)
                    except Exception as e:
                        print(f"[视频分析] 进度回调错误: {e}")
                
                # 每100帧打印一次进度
                if frame_index % 100 == 0:
                    elapsed = time.time() - start_time
                    fps_analysis = frame_index / elapsed if elapsed > 0 else 0
                    print(f"[视频分析] 进度: {frame_index}/{self.total_frames} "
                          f"({frame_index/self.total_frames*100:.1f}%), "
                          f"分析速度: {fps_analysis:.1f} FPS")
            
            elapsed = time.time() - start_time
            print(f"[视频分析] 分析完成！")
            print(f"  总帧数: {len(self.analysis_results)}")
            print(f"  异常事件数: {len(self.timeline_events)}")
            print(f"  耗时: {elapsed:.2f} 秒")
            
            return True
            
        except Exception as e:
            print(f"[视频分析] 分析过程出现严重错误: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_analysis_result_at_time(self, timestamp: float) -> Optional[Dict]:
        """
        获取指定时间的分析结果
        
        Args:
            timestamp: 时间（秒）
            
        Returns:
            Optional[Dict]: 分析结果，未找到返回None
        """
        frame_index = int(timestamp * self.fps)
        if 0 <= frame_index < len(self.analysis_results):
            return self.analysis_results[frame_index]
        return None
    
    def get_timeline_events(self) -> List[Dict]:
        """获取所有时间轴事件"""
        return self.timeline_events
    
    def get_suspicious_periods(self, top_n: int = 10) -> List[Dict]:
        """
        获取最可疑的时间段
        
        Args:
            top_n: 返回前N个
            
        Returns:
            List[Dict]: 可疑时间段列表
        """
        # 从judgment_model获取可疑时间段
        timeline_analysis = self.judgment_model.get_timeline_analysis()
        if isinstance(timeline_analysis, dict):
            suspicious_periods = timeline_analysis.get('suspicious_periods', [])
        else:
            suspicious_periods = []
        
        # 转换为视频时间格式
        video_periods = []
        for period in suspicious_periods[:top_n]:
            video_periods.append({
                'start_time': period.get('start_time', 0),
                'end_time': period.get('end_time', 0),
                'duration': period.get('duration', 0),
                'credibility': period.get('credibility', 1.0),
                'eye_abnormality': period.get('eye_abnormality', 0),
                'facial_abnormality': period.get('facial_abnormality', 0),
                'audio_abnormality': period.get('audio_abnormality', 0),
                'body_abnormality': period.get('body_abnormality', 0),
                'heart_abnormality': period.get('heart_abnormality', 0),
                'severity': period.get('severity', '未知'),
                # 添加详细指标
                'blink_rate': period.get('blink_rate', 0),
                'gaze_direction': period.get('gaze_direction', 'center'),
                'au4': period.get('au4', 0),
                'au12': period.get('au12', 0),
                'au14': period.get('au14', 0),
                'au15': period.get('au15', 0),
                'au23': period.get('au23', 0),
                'pitch_change': period.get('pitch_change', 0),
                'pause_count': period.get('pause_count', 0),
                'hand_to_face': period.get('hand_to_face', 0),
                'posture_change': period.get('posture_change', 0),
                'heart_rate': period.get('heart_rate', 0)
            })
        
        return video_periods
    
    def close(self):
        """关闭视频分析器"""
        if self.video_cap:
            self.video_cap.release()
        self.video_cap = None
        self.video_path = None


