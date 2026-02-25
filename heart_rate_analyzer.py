"""
心率和脉搏分析模块
使用rPPG（remote photoplethysmography）技术从RGB视频中提取心率
基于面部皮肤颜色的微小变化
"""

import numpy as np
import cv2
from collections import deque
from scipy import signal
import time
from typing import Dict, Tuple, Optional
import mediapipe as mp


class HeartRateAnalyzer:
    """
    心率分析器 - 通过摄像头检测心率和脉搏
    使用rPPG技术分析面部皮肤颜色变化
    """
    
    def __init__(self, buffer_size: int = 150):  # 增加到150帧（5秒@30fps），确保FFT频率范围足够
        """
        初始化心率分析器
        
        Args:
            buffer_size: 缓冲区大小（帧数），需要足够大以获得足够的频率分辨率
        """
        # 初始化MediaPipe Face Mesh（用于前额检测）
        # 使用更宽松的参数以提高检测率
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            static_image_mode=False,
            max_num_faces=1,
            refine_landmarks=True,  # 启用精细标记点（包含前额）
            min_detection_confidence=0.2,  # 进一步降低检测阈值
            min_tracking_confidence=0.2   # 进一步降低跟踪阈值
        )
        print("[心率] MediaPipe FaceMesh已初始化（检测阈值=0.2, refine=True, buffer=150）")
        
        # RGB通道信号缓冲区 - 更小的缓冲区
        self.buffer_size = buffer_size
        self.red_channel = deque(maxlen=buffer_size)
        self.green_channel = deque(maxlen=buffer_size)
        self.blue_channel = deque(maxlen=buffer_size)
        
        # 时间戳缓冲区
        self.timestamps = deque(maxlen=buffer_size)
        
        # 心率历史记录（缩短以提高灵敏度）
        self.heart_rate_history = deque(maxlen=10)  # 从15降低到10，更快响应变化
        self.heart_rate_timestamps = deque(maxlen=10)
        
        # 当前心率和置信度
        self.current_heart_rate = 0.0
        self.confidence = 0.0
        
        # 采样率（fps）
        self.fps = 30.0
        
        # 心率正常范围（60-100 bpm）
        self.normal_hr_range = (60, 100)
        
        # 滤波器参数
        self.lowcut = 0.8  # 48 bpm
        self.highcut = 3.0  # 180 bpm
        
        # 面部ROI（前额区域最佳）
        self.forehead_roi = None
        
        # 统计信息
        self.frame_count = 0
        self.valid_hr_count = 0
        
        print("心率分析器初始化完成")
    
    def extract_forehead_roi(self, frame: np.ndarray, results) -> Optional[np.ndarray]:
        """
        提取前额区域作为ROI（最适合心率检测）
        
        Args:
            frame: RGB图像帧
            results: MediaPipe处理结果
            
        Returns:
            前额区域的RGB平均值
        """
        try:
            if results is None or not results.multi_face_landmarks:
                if not hasattr(self, '_no_face_count'):
                    self._no_face_count = 0
                self._no_face_count += 1
                
                # 每60帧提示一次
                if self._no_face_count == 60 or self._no_face_count % 300 == 0:
                    print(f"[心率DEBUG] ✗ 连续{self._no_face_count}帧未检测到面部")
                    print(f"[心率DEBUG] 这会导致心率检测完全无法工作！")
                return None
            
            face_landmarks = results.multi_face_landmarks[0]
            
            height, width = frame.shape[:2]
            
            # 提取前额关键点（MediaPipe索引）
            # 使用眉毛上方和发际线下方的区域
            forehead_indices = [10, 338, 297, 332, 284, 251, 389, 356, 454, 
                               323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 
                               148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127]
            
            # 转换为像素坐标
            points = []
            for idx in forehead_indices:
                if idx < len(face_landmarks.landmark):
                    landmark = face_landmarks.landmark[idx]
                    x = int(landmark.x * width)
                    y = int(landmark.y * height)
                    points.append([x, y])
            
            if len(points) < 3:
                if not hasattr(self, '_insufficient_points_warned'):
                    print(f"[心率DEBUG] 前额标记点不足: {len(points)}")
                    self._insufficient_points_warned = True
                return None
            
            # 创建掩码
            points = np.array(points, dtype=np.int32)
            mask = np.zeros((height, width), dtype=np.uint8)
            cv2.fillConvexPoly(mask, points, 255)
            
            # 提取ROI的平均颜色值
            roi_pixels = frame[mask > 0]
            
            if len(roi_pixels) == 0:
                if not hasattr(self, '_empty_roi_warned'):
                    print("[心率DEBUG] ROI区域为空")
                    self._empty_roi_warned = True
                return None
            
            # 首次成功提取时输出信息
            if not hasattr(self, '_first_roi_success'):
                print(f"[心率DEBUG] ✓ 成功提取ROI，像素数={len(roi_pixels)}")
                self._first_roi_success = True
            
            # 计算每个通道的平均值
            mean_rgb = np.mean(roi_pixels, axis=0)
            
            # 调试：检查ROI颜色值
            if not hasattr(self, '_roi_color_checked'):
                print(f"[心率DEBUG] ROI颜色值: R={mean_rgb[0]:.1f}, G={mean_rgb[1]:.1f}, B={mean_rgb[2]:.1f}")
                if np.all(mean_rgb < 1.0):
                    print(f"[心率DEBUG] ✗ 警告：颜色值接近0，可能是暗场或曝光问题")
                elif np.all(mean_rgb > 250.0):
                    print(f"[心率DEBUG] ✗ 警告：颜色值接近255，可能过曝")
                else:
                    print(f"[心率DEBUG] ✓ 颜色值正常")
                self._roi_color_checked = True
            
            return mean_rgb
            
        except Exception as e:
            if not hasattr(self, '_roi_error_warned'):
                print(f"[心率DEBUG] 提取前额ROI错误: {e}")
                self._roi_error_warned = True
            return None
    
    def bandpass_filter(self, data: np.ndarray, fs: float) -> np.ndarray:
        """
        带通滤波器：保留心率频率范围
        
        Args:
            data: 输入信号
            fs: 采样频率
            
        Returns:
            滤波后的信号
        """
        try:
            # 设计Butterworth带通滤波器
            nyquist = 0.5 * fs
            low = self.lowcut / nyquist
            high = self.highcut / nyquist
            
            # 确保频率在有效范围内
            low = max(0.01, min(0.99, low))
            high = max(0.01, min(0.99, high))
            
            if low >= high:
                return data
            
            b, a = signal.butter(3, [low, high], btype='band')
            filtered_data = signal.filtfilt(b, a, data)
            
            return filtered_data
            
        except Exception as e:
            # print(f"滤波错误: {e}")
            return data
    
    def calculate_heart_rate(self) -> Tuple[float, float]:
        """
        从信号中计算心率
        
        Returns:
            (心率 bpm, 置信度)
        """
        try:
            buffer_len = len(self.green_channel)
            min_required = 60  # 增加到60帧（约2秒），确保FFT有效
            if buffer_len < min_required:
                # 数据不足，继续积累
                if not hasattr(self, '_insufficient_data_count'):
                    self._insufficient_data_count = 0
                self._insufficient_data_count += 1
                
                # 每10次提示一次
                if self._insufficient_data_count == 1 or self._insufficient_data_count % 10 == 0:
                    print(f"[心率DEBUG] 数据积累中: {buffer_len}/60 (至少需要60帧，约2秒)")
                return 0.0, 0.0
            
            # 首次计算时输出信息
            if not hasattr(self, '_first_calculation'):
                print(f"[心率DEBUG] 开始计算，缓冲区={buffer_len}")
                self._first_calculation = True
            
            # 使用绿色通道（对血液流动最敏感）
            signal_data = np.array(list(self.green_channel))
            
            # 调试：检查原始信号
            signal_mean = np.mean(signal_data)
            signal_std = np.std(signal_data)
            signal_min = np.min(signal_data)
            signal_max = np.max(signal_data)
            
            if not hasattr(self, '_signal_stats_shown'):
                print(f"[心率DEBUG] 原始信号统计:")
                print(f"  均值={signal_mean:.2f}, 标准差={signal_std:.4f}")
                print(f"  范围=[{signal_min:.2f}, {signal_max:.2f}]")
                self._signal_stats_shown = True
            
            # 检查信号是否有效
            if signal_std < 0.01:  # 标准差太小说明信号是常数
                # 每次都警告直到问题解决（移除_constant_signal_warned限制）
                if not hasattr(self, '_constant_signal_count'):
                    self._constant_signal_count = 0
                self._constant_signal_count += 1
                
                if self._constant_signal_count % 5 == 1:  # 每5次输出一次
                    print(f"[心率DEBUG] ✗✗✗ 原因1：信号几乎是常数（标准差={signal_std:.6f}）")
                    print(f"[心率DEBUG] 这意味着：前额颜色完全不变化")
                    print(f"[心率DEBUG] 可能原因：")
                    print(f"  1. 光照太暗/太亮（调整光线）")
                    print(f"  2. 前额未被检测到（查看上面的'面部检测率'）")
                    print(f"  3. 摄像头自动曝光失控（调整摄像头设置）")
                    print(f"  4. 面部完全静止（轻微移动试试）")
                return 0.0, 0.0
            
            # 去趋势（移除直流分量）
            signal_data = signal.detrend(signal_data)
            
            # 调试：去趋势后的信号
            detrend_std = np.std(signal_data)
            if not hasattr(self, '_detrend_stats_shown'):
                print(f"[心率DEBUG] 去趋势后: 标准差={detrend_std:.4f}")
                self._detrend_stats_shown = True
            
            # 计算实际采样率
            if len(self.timestamps) > 1:
                time_span = self.timestamps[-1] - self.timestamps[0]
                actual_fps = len(self.timestamps) / time_span if time_span > 0 else 30.0
                
                # 调试：显示实际FPS计算
                if not hasattr(self, '_fps_shown'):
                    print(f"[心率DEBUG] 实际FPS计算: 样本数={len(self.timestamps)}, 时间跨度={time_span:.2f}s, FPS={actual_fps:.2f}")
                    self._fps_shown = True
                
                # 限制FPS范围，避免异常值
                if actual_fps < 10 or actual_fps > 60:
                    if not hasattr(self, '_fps_clamped_warned'):
                        print(f"[心率DEBUG] ✗ FPS异常({actual_fps:.2f})，使用默认值30.0")
                        self._fps_clamped_warned = True
                    actual_fps = 30.0
            else:
                actual_fps = 30.0
            
            # 带通滤波
            filtered_signal = self.bandpass_filter(signal_data, actual_fps)
            
            # 调试：滤波后的信号
            filtered_std = np.std(filtered_signal)
            if not hasattr(self, '_filtered_stats_shown'):
                print(f"[心率DEBUG] 滤波后: 标准差={filtered_std:.4f}, FPS={actual_fps:.1f}")
                self._filtered_stats_shown = True
            
            if filtered_std < 0.001:
                # 每次都警告
                if not hasattr(self, '_filtered_weak_count'):
                    self._filtered_weak_count = 0
                self._filtered_weak_count += 1
                
                if self._filtered_weak_count % 5 == 1:
                    print(f"[心率DEBUG] ✗✗✗ 原因2：滤波后信号太弱（标准差={filtered_std:.6f}）")
                    print(f"[心率DEBUG] 滤波器过滤掉了所有信号")
                    print(f"[心率DEBUG] 原始信号虽然有变化，但不在心率频率范围内")
                return 0.0, 0.0
            
            # FFT分析
            fft_data = np.fft.fft(filtered_signal)
            fft_freq = np.fft.fftfreq(len(filtered_signal), 1.0 / actual_fps)
            
            # 只取正频率部分
            positive_freqs = fft_freq > 0
            fft_data = np.abs(fft_data[positive_freqs])
            fft_freq = fft_freq[positive_freqs]
            
            # 心率频率范围（Hz）
            hr_freq_range = (self.lowcut, self.highcut)
            valid_range = (fft_freq >= hr_freq_range[0]) & (fft_freq <= hr_freq_range[1])
            
            if not np.any(valid_range):
                # 每次都警告
                if not hasattr(self, '_no_valid_freq_count'):
                    self._no_valid_freq_count = 0
                self._no_valid_freq_count += 1
                
                if self._no_valid_freq_count % 5 == 1:
                    print(f"[心率DEBUG] ✗✗✗ 原因3：无有效频率范围")
                    print(f"[心率DEBUG] FFT频率范围: {fft_freq.min():.3f} - {fft_freq.max():.3f} Hz")
                    print(f"[心率DEBUG] 心率范围: {hr_freq_range[0]:.3f} - {hr_freq_range[1]:.3f} Hz")
                return 0.0, 0.0
            
            # 找到最大功率对应的频率
            valid_fft = fft_data[valid_range]
            valid_freqs = fft_freq[valid_range]
            
            if len(valid_fft) == 0:
                if not hasattr(self, '_empty_valid_fft_warned'):
                    print(f"[心率DEBUG] ✗ 有效FFT数据为空")
                    self._empty_valid_fft_warned = True
                return 0.0, 0.0
            
            peak_idx = np.argmax(valid_fft)
            peak_freq = valid_freqs[peak_idx]
            
            # 调试：FFT峰值信息
            if not hasattr(self, '_fft_peak_shown'):
                print(f"[心率DEBUG] FFT峰值:")
                print(f"  频率={peak_freq:.3f} Hz")
                print(f"  对应心率={peak_freq * 60:.1f} BPM")
                print(f"  有效频率数量={len(valid_freqs)}")
                self._fft_peak_shown = True
            
            # 转换为BPM（每分钟心跳次数）
            heart_rate = peak_freq * 60.0
            
            # 计算置信度（基于峰值强度和信噪比）
            peak_power = valid_fft[peak_idx]
            mean_power = np.mean(valid_fft)
            snr = peak_power / mean_power if mean_power > 0 else 0
            
            # 置信度评分（0-1），降低要求提高灵敏度
            confidence = min(1.0, snr / 5.0)  # 从10.0降低到5.0，更容易获得高置信度
            
            # 首次计算结果时输出详细信息
            if not hasattr(self, '_first_result_shown'):
                print(f"[心率DEBUG] 首次计算结果: HR={heart_rate:.1f} BPM, 置信={confidence:.3f}, SNR={snr:.2f}")
                print(f"[心率DEBUG] 信号范围: R={np.std(list(self.red_channel)):.2f}, "
                      f"G={np.std(list(self.green_channel)):.2f}, "
                      f"B={np.std(list(self.blue_channel)):.2f}")
                self._first_result_shown = True
            
            # 合理性检查
            if heart_rate < 40 or heart_rate > 200:
                if not hasattr(self, '_out_of_range_warned'):
                    print(f"[心率DEBUG] 心率超出范围: {heart_rate:.1f} BPM")
                    self._out_of_range_warned = True
                return 0.0, 0.0
            
            # 置信度太低
            if confidence < 0.005:  # 从0.01降低到0.005，更容易接受
                if not hasattr(self, '_low_confidence_count'):
                    self._low_confidence_count = 0
                self._low_confidence_count += 1
                if self._low_confidence_count == 1 or self._low_confidence_count % 50 == 0:
                    print(f"[心率DEBUG] 置信度太低: {confidence:.3f} (需要>0.005), SNR={snr:.2f}")
                    print(f"[心率DEBUG] 建议: 增强光照、保持静止、确保前额清晰可见")
            
            return heart_rate, confidence
            
        except Exception as e:
            if not hasattr(self, '_calc_error_warned'):
                print(f"[心率DEBUG] 计算心率错误: {e}")
                import traceback
                traceback.print_exc()
                self._calc_error_warned = True
            return 0.0, 0.0
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, Dict]:
        """
        处理单帧并更新心率数据
        
        Args:
            frame: RGB图像帧
            
        Returns:
            (处理后的帧, 心率指标字典)
        """
        try:
            self.frame_count += 1
            current_time = time.time()
            
            # 确保帧是RGB格式且数据类型正确
            if frame is None or frame.size == 0:
                if not hasattr(self, '_empty_frame_warned'):
                    print("[心率DEBUG] 收到空帧")
                    self._empty_frame_warned = True
                return frame, self.get_current_metrics()
            
            # 确保是uint8类型（MediaPipe要求）
            if frame.dtype != np.uint8:
                frame = frame.astype(np.uint8)
                if not hasattr(self, '_dtype_converted'):
                    print(f"[心率DEBUG] 帧类型转换为uint8")
                    self._dtype_converted = True
            
            # 确保是RGB三通道
            if len(frame.shape) != 3 or frame.shape[2] != 3:
                if not hasattr(self, '_invalid_channels_warned'):
                    print(f"[心率DEBUG] 帧格式错误: shape={frame.shape}")
                    self._invalid_channels_warned = True
                return frame, self.get_current_metrics()
            
            # 确保帧被正确复制（避免内存问题）
            frame_copy = np.ascontiguousarray(frame, dtype=np.uint8)
            
            # 使用MediaPipe检测面部
            results = self.face_mesh.process(frame_copy)
            
            # 额外调试：检查检测结果
            if not hasattr(self, '_detection_stats'):
                self._detection_stats = {'total': 0, 'detected': 0}
            
            self._detection_stats['total'] += 1
            if results and results.multi_face_landmarks:
                self._detection_stats['detected'] += 1
            
            # 每30帧输出检测率
            if self._detection_stats['total'] % 30 == 0:
                rate = self._detection_stats['detected'] / self._detection_stats['total'] * 100
                print(f"[心率DEBUG] 面部检测率: {self._detection_stats['detected']}/{self._detection_stats['total']} ({rate:.1f}%)")
                
                # 检测率警告和建议
                if rate < 10:
                    print(f"[心率DEBUG] ✗✗✗ 检测率极低！心率检测不可能工作")
                    print(f"[心率DEBUG] 立即行动:")
                    print(f"  1. 增强光照（打开所有灯）")
                    print(f"  2. 面部正对摄像头")
                    print(f"  3. 调整距离（50-100cm）")
                    print(f"  4. 前额清晰可见、无遮挡")
                elif rate < 30:
                    print(f"[心率DEBUG] ✗ 检测率太低，需要改善")
                elif rate < 50:
                    print(f"[心率DEBUG] △ 检测率偏低，建议改善")
                else:
                    print(f"[心率DEBUG] ✓ 检测率正常")
            
            # 提取前额ROI
            roi_rgb = self.extract_forehead_roi(frame, results)
            
            # 强制显示ROI提取失败的次数（前100帧）
            if roi_rgb is None:
                if not hasattr(self, '_roi_fail_count'):
                    self._roi_fail_count = 0
                self._roi_fail_count += 1
                
                if self._roi_fail_count <= 5 or self._roi_fail_count % 30 == 0:
                    print(f"[心率DEBUG] ✗ 前额ROI提取失败（第{self._roi_fail_count}次）")
                    if not results or not results.multi_face_landmarks:
                        print(f"[心率DEBUG] ✗✗✗ 原因0：MediaPipe未检测到面部")
                        print(f"[心率DEBUG] 心率检测100%依赖面部检测")
                        print(f"[心率DEBUG] 解决方法：")
                        print(f"  1. 打开所有灯光，增强照明")
                        print(f"  2. 面部正对摄像头，距离50-100cm")
                        print(f"  3. 确保前额清晰可见")
            
            if roi_rgb is not None:
                # 添加到缓冲区
                self.red_channel.append(roi_rgb[0])
                self.green_channel.append(roi_rgb[1])
                self.blue_channel.append(roi_rgb[2])
                self.timestamps.append(current_time)
                
                # 每3帧计算一次心率（提高更新频率）
                if self.frame_count % 3 == 0:  # 从5改为3，更频繁更新
                    heart_rate, confidence = self.calculate_heart_rate()
                    
                    # 调试：显示每次计算结果
                    if not hasattr(self, '_calc_count'):
                        self._calc_count = 0
                    self._calc_count += 1
                    
                    # 强制输出详细诊断信息（特别是前50次或HR=0的情况）
                    if self._calc_count <= 50 or heart_rate == 0.0 or self._calc_count % 20 == 0:
                        print(f"[心率DEBUG] 第{self._calc_count}次计算: HR={heart_rate:.1f}, 置信={confidence:.3f}, 是否接受={confidence > 0.002}")
                        if heart_rate == 0.0:
                            print(f"[心率DEBUG] ✗✗✗ 计算失败！请查看上面的详细错误信息")
                    
                    if confidence > 0.002:  # 进一步降低阈值到0.002，更容易接受心率数据
                        self.current_heart_rate = heart_rate
                        self.confidence = confidence
                        self.heart_rate_history.append(heart_rate)
                        self.heart_rate_timestamps.append(current_time)
                        self.valid_hr_count += 1
                        
                        if self.valid_hr_count == 1:
                            print(f"[心率DEBUG] ★首次接受心率数据★ HR={heart_rate:.1f} BPM, 置信={confidence:.3f}")
            
            return frame, self.get_current_metrics()
            
        except Exception as e:
            print(f"处理帧错误: {e}")
            return frame, self.get_current_metrics()
    
    def get_current_metrics(self) -> Dict:
        """
        获取当前心率指标
        
        Returns:
            心率指标字典
        """
        # 计算平均心率（最近10秒）
        current_time = time.time()
        recent_hrs = []
        for i, hr in enumerate(self.heart_rate_history):
            if len(self.heart_rate_timestamps) > i:
                if current_time - self.heart_rate_timestamps[i] <= 10:
                    recent_hrs.append(hr)
        
        avg_heart_rate = np.mean(recent_hrs) if recent_hrs else self.current_heart_rate
        
        # 计算心率变异性（HRV）
        hrv = np.std(recent_hrs) if len(recent_hrs) > 1 else 0.0
        
        # 判断心率是否异常
        is_elevated = avg_heart_rate > self.normal_hr_range[1]
        is_low = avg_heart_rate < self.normal_hr_range[0] and avg_heart_rate > 0
        
        # 计算异常评分（用于测谎判断）
        abnormality_score = 0.0
        if is_elevated:
            # 心率超过正常值，可能表示紧张或撒谎
            excess = avg_heart_rate - self.normal_hr_range[1]
            abnormality_score = min(1.0, excess / 40.0)  # 超过140视为最大异常
        elif is_low:
            # 心率过低（排除静息状态）
            deficit = self.normal_hr_range[0] - avg_heart_rate
            abnormality_score = min(0.5, deficit / 20.0)
        
        # 快速心率变化也是异常指标
        if len(recent_hrs) >= 2:
            hr_change_rate = abs(recent_hrs[-1] - recent_hrs[0]) / len(recent_hrs)
            if hr_change_rate > 2.0:  # 每秒变化超过2bpm
                abnormality_score = max(abnormality_score, min(1.0, hr_change_rate / 5.0))
        
        return {
            'heart_rate': self.current_heart_rate,
            'avg_heart_rate': avg_heart_rate,
            'confidence': self.confidence,
            'hrv': hrv,
            'is_elevated': is_elevated,
            'is_low': is_low,
            'abnormality_score': abnormality_score,
            'buffer_filled': len(self.green_channel) / self.buffer_size,
            'valid_measurements': self.valid_hr_count
        }
    
    def reset(self):
        """重置分析器"""
        self.red_channel.clear()
        self.green_channel.clear()
        self.blue_channel.clear()
        self.timestamps.clear()
        self.heart_rate_history.clear()
        self.heart_rate_timestamps.clear()
        self.current_heart_rate = 0.0
        self.confidence = 0.0
        self.frame_count = 0
        self.valid_hr_count = 0
        print("心率分析器已重置")
    
    def __del__(self):
        """析构函数，关闭FaceMesh"""
        if hasattr(self, 'face_mesh'):
            self.face_mesh.close()

