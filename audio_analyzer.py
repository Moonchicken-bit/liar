"""
语音分析模块
分析语音的基频、语速和停顿特征

学术依据：
1. Vrij, A. (2008). Detecting lies and deceit: Pitfalls and opportunities.
2. DePaulo, B. M., et al. (2003). Cues to deception. Psychological Bulletin, 129(1), 74-118.
3. Newman, M. L., et al. (2003). Lying words: Predicting deception from linguistic styles.
"""

import numpy as np
import librosa
import soundfile as sf
from collections import deque
import time
from typing import Dict, Optional
import threading
import pyaudio
import config


class AudioAnalyzer:
    """
    语音分析器
    实时分析语音特征以检测压力和认知负荷
    """
    
    def __init__(self):
        """初始化语音分析器"""
        # PyAudio设置
        self.audio_interface = None
        self.stream = None
        self.is_recording = False
        
        # 音频参数
        self.sample_rate = config.AUDIO_PARAMETERS['sample_rate']
        self.chunk_size = config.AUDIO_PARAMETERS['chunk_size']
        
        # 音频缓冲区
        self.audio_buffer = deque(maxlen=config.BUFFER_SIZE * 10)
        
        # 基频（音调）历史
        self.pitch_history = deque(maxlen=config.BUFFER_SIZE)
        self.baseline_pitch = None
        
        # 语速历史
        self.speech_rate_history = deque(maxlen=config.BUFFER_SIZE)
        
        # 停顿检测
        self.pause_events = deque(maxlen=100)
        self.is_speaking = False
        self.silence_start = None
        
        # 能量历史（用于语音活动检测）
        self.energy_history = deque(maxlen=config.BUFFER_SIZE)
        
    def initialize_audio(self):
        """
        初始化音频输入
        
        根据 Vrij (2008)，语音特征变化（音调、语速、停顿）
        可能反映说谎时的认知负荷和情绪压力
        """
        try:
            self.audio_interface = pyaudio.PyAudio()
            
            # 获取默认输入设备
            try:
                default_input = self.audio_interface.get_default_input_device_info()
                device_index = default_input['index']
                device_name = default_input['name']
                print(f"[音频] 使用输入设备: {device_name} (索引: {device_index})")
            except Exception as e:
                print(f"[音频] 无法获取默认输入设备: {e}")
                device_index = None
            
            # 打开音频流
            self.stream = self.audio_interface.open(
                format=pyaudio.paFloat32,
                channels=1,
                rate=self.sample_rate,
                input=True,
                input_device_index=device_index,  # 明确指定设备
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )
            
            self.is_recording = True
            print(f"[音频] 音频流已启动 (采样率: {self.sample_rate} Hz)")
            return True
            
        except Exception as e:
            print(f"[音频] 音频初始化失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """
        音频流回调函数
        
        Args:
            in_data: 输入音频数据
            frame_count: 帧数
            time_info: 时间信息
            status: 状态
            
        Returns:
            Tuple: (None, pyaudio.paContinue)
        """
        if self.is_recording:
            # 转换为numpy数组
            audio_data = np.frombuffer(in_data, dtype=np.float32)
            self.audio_buffer.extend(audio_data)
        
        return (None, pyaudio.paContinue)
    
    def calculate_pitch(self, audio_segment: np.ndarray) -> Optional[float]:
        """
        计算基频（F0）- 优化版（解决卡顿）
        
        根据 DePaulo et al. (2003)，撒谎时声音音调可能升高
        这是由于紧张和压力导致的声带紧张
        
        Args:
            audio_segment: 音频片段
            
        Returns:
            Optional[float]: 基频值（Hz），如果检测失败返回None
        """
        if len(audio_segment) == 0:
            return None
        
        try:
            # 优化：降采样以提高速度
            if len(audio_segment) > self.sample_rate:
                # 只取最近1秒的数据
                audio_segment = audio_segment[-self.sample_rate:]
            
            # 优化：使用更快的参数
            f0, voiced_flag, voiced_probs = librosa.pyin(
                audio_segment,
                fmin=80,  # 简化参数
                fmax=400,  # 简化参数
                sr=self.sample_rate,
                frame_length=2048,  # 增大帧长度以提高速度
                hop_length=512  # 增大跳跃长度
            )
            
            # 只取有声部分的基频
            valid_f0 = f0[~np.isnan(f0)]
            
            if len(valid_f0) > 0:
                # 返回中位数基频（比平均值更稳定）
                median_pitch = np.median(valid_f0)
                return float(median_pitch)
            
            return None
            
        except Exception as e:
            # print(f"基频计算失败: {e}")
            return None
    
    def calculate_energy(self, audio_segment: np.ndarray) -> float:
        """
        计算音频能量
        用于语音活动检测（VAD）
        
        Args:
            audio_segment: 音频片段
            
        Returns:
            float: 能量值
        """
        if len(audio_segment) == 0:
            return 0.0
        
        # 计算RMS能量
        energy = np.sqrt(np.mean(audio_segment ** 2))
        return energy
    
    def detect_speech_activity(self, energy: float, threshold: float = 0.005) -> bool:
        """
        检测语音活动
        
        Args:
            energy: 当前能量值
            threshold: 能量阈值
            
        Returns:
            bool: 是否正在说话
        """
        return energy > threshold
    
    def detect_pause(self, is_speaking_now: bool) -> Optional[float]:
        """
        检测停顿
        
        根据 Vrij (2008) 和 DePaulo et al. (2003)，
        撒谎时可能出现更多和更长的停顿，因为需要时间构思谎言
        
        Args:
            is_speaking_now: 当前是否在说话
            
        Returns:
            Optional[float]: 停顿时长（秒），如果没有停顿返回None
        """
        current_time = time.time()
        pause_duration = None
        
        # 检测从说话到沉默的转换
        if self.is_speaking and not is_speaking_now:
            self.silence_start = current_time
        
        # 检测从沉默到说话的转换
        elif not self.is_speaking and is_speaking_now:
            if self.silence_start is not None:
                pause_duration = current_time - self.silence_start
                
                # 只记录有意义的停顿（>0.3秒）
                if pause_duration > 0.3:
                    self.pause_events.append({
                        'timestamp': current_time,
                        'duration': pause_duration
                    })
                
                self.silence_start = None
        
        self.is_speaking = is_speaking_now
        
        return pause_duration
    
    def analyze_audio_chunk(self) -> Dict:
        """
        分析当前音频缓冲区
        
        Returns:
            Dict: 音频分析结果
        """
        if len(self.audio_buffer) < self.chunk_size:
            return {
                'pitch': None,
                'energy': 0.0,
                'is_speaking': False,
                'pause_duration': None
            }
        
        # 获取最近的音频数据
        audio_array = np.array(list(self.audio_buffer)[-self.sample_rate:])  # 最近1秒
        
        current_time = time.time()
        
        # 计算能量
        energy = self.calculate_energy(audio_array)
        self.energy_history.append({
            'timestamp': current_time,
            'energy': energy
        })
        
        # 语音活动检测
        is_speaking_now = self.detect_speech_activity(energy)
        
        # 检测停顿
        pause_duration = self.detect_pause(is_speaking_now)
        
        # 计算基频（只在说话时）
        pitch = None
        if is_speaking_now:
            pitch = self.calculate_pitch(audio_array)
            
            if pitch is not None:
                # 初始化基线
                if self.baseline_pitch is None:
                    self.baseline_pitch = pitch
                
                self.pitch_history.append({
                    'timestamp': current_time,
                    'pitch': pitch
                })
        
        return {
            'pitch': pitch,
            'energy': energy,
            'is_speaking': is_speaking_now,
            'pause_duration': pause_duration
        }
    
    def calculate_pitch_statistics(self) -> Dict:
        """
        计算基频统计数据
        
        Returns:
            Dict: 基频统计信息
        """
        if len(self.pitch_history) == 0:
            return {
                'current_pitch': 0,
                'baseline_pitch': self.baseline_pitch or 0,
                'pitch_change': 0,
                'pitch_variability': 0
            }
        
        recent_pitches = [item['pitch'] for item in list(self.pitch_history)[-30:]]
        
        current_pitch = recent_pitches[-1] if recent_pitches else 0
        pitch_change = 0
        
        if self.baseline_pitch and self.baseline_pitch > 0:
            pitch_change = current_pitch - self.baseline_pitch
        
        # 计算音调变异性（标准差）
        pitch_variability = np.std(recent_pitches) if len(recent_pitches) > 1 else 0
        
        return {
            'current_pitch': current_pitch,
            'baseline_pitch': self.baseline_pitch or 0,
            'pitch_change': pitch_change,
            'pitch_variability': pitch_variability
        }
    
    def calculate_pause_statistics(self) -> Dict:
        """
        计算停顿统计数据
        
        Returns:
            Dict: 停顿统计信息
        """
        current_time = time.time()
        
        # 统计最近60秒内的停顿
        recent_pauses = [p for p in self.pause_events 
                        if current_time - p['timestamp'] <= 60]
        
        if len(recent_pauses) == 0:
            return {
                'pause_count': 0,
                'avg_pause_duration': 0,
                'max_pause_duration': 0,
                'total_pause_time': 0
            }
        
        durations = [p['duration'] for p in recent_pauses]
        
        return {
            'pause_count': len(recent_pauses),
            'avg_pause_duration': np.mean(durations),
            'max_pause_duration': np.max(durations),
            'total_pause_time': np.sum(durations)
        }
    
    def get_audio_analysis_score(self) -> float:
        """
        计算语音异常评分
        
        综合基频变化、停顿模式
        返回0-1之间的分数，1表示完全正常，0表示高度异常
        
        Returns:
            float: 语音正常性评分
        """
        score = 1.0
        
        # 1. 基频变化评分
        pitch_stats = self.calculate_pitch_statistics()
        if abs(pitch_stats['pitch_change']) > config.AUDIO_PARAMETERS['pitch_change_threshold']:
            score -= 0.3
        
        # 2. 停顿评分
        pause_stats = self.calculate_pause_statistics()
        
        # 过多停顿
        if pause_stats['pause_count'] > 10:  # 每分钟超过10次停顿
            score -= 0.2
        
        # 过长停顿
        if pause_stats['max_pause_duration'] > config.AUDIO_PARAMETERS['pause_duration_threshold']:
            score -= 0.3
        
        # 确保分数在0-1范围内
        score = max(0.0, min(1.0, score))
        
        return score
    
    def get_current_metrics(self) -> Dict:
        """
        获取当前语音分析指标
        
        Returns:
            Dict: 当前指标数据
        """
        pitch_stats = self.calculate_pitch_statistics()
        pause_stats = self.calculate_pause_statistics()
        
        # 获取当前能量
        current_energy = 0
        if len(self.energy_history) > 0:
            current_energy = self.energy_history[-1]['energy']
        
        return {
            'pitch': pitch_stats,
            'pause': pause_stats,
            'energy': current_energy,
            'is_speaking': self.is_speaking,
            'abnormality_score': 1.0 - self.get_audio_analysis_score()
        }
    
    def stop_recording(self):
        """停止录音并释放资源"""
        self.is_recording = False
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        
        if self.audio_interface:
            self.audio_interface.terminate()
    
    def __del__(self):
        """析构函数"""
        self.stop_recording()

