"""
简化版音频录制模块
支持多种录音方案
"""

import threading
import time
import os
from collections import deque
import numpy as np


class AudioRecorder:
    """简化版音频录制器"""
    
    def __init__(self, sample_rate=16000, channels=1, chunk_size=1024):
        """
        初始化录音器
        
        Args:
            sample_rate: 采样率（Hz）
            channels: 声道数
            chunk_size: 每次读取的帧数
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_size = chunk_size
        
        # 录音状态
        self.is_recording = False
        self.recording_thread = None
        
        # 音频缓冲区（保存最近5分钟的音频）
        max_buffer_size = int(sample_rate * 60 * 5 / chunk_size)
        self.audio_buffer = deque(maxlen=max_buffer_size)
        
        # 时间戳记录
        self.start_time = None
        self.buffer_timestamps = deque(maxlen=max_buffer_size)
        
        # 音频片段保存目录
        self.audio_segments_dir = 'audio_segments'
        if not os.path.exists(self.audio_segments_dir):
            os.makedirs(self.audio_segments_dir)
        
        # 尝试初始化录音引擎
        self.audio_engine = None
        self.stream = None
        self._init_audio_engine()
    
    def _init_audio_engine(self):
        """初始化录音引擎"""
        # 尝试方案1：PyAudio
        try:
            import pyaudio
            self.audio_engine = pyaudio.PyAudio()
            print("[录音器] 使用PyAudio引擎")
            return
        except ImportError:
            print("[录音器] PyAudio未安装，尝试备用方案...")
        except Exception as e:
            print(f"[录音器] PyAudio初始化失败: {e}")
        
        # 方案2：sounddevice（备用）
        try:
            import sounddevice as sd
            self.audio_engine = 'sounddevice'
            print("[录音器] 使用sounddevice引擎")
            return
        except ImportError:
            print("[录音器] sounddevice未安装")
        except Exception as e:
            print(f"[录音器] sounddevice初始化失败: {e}")
        
        # 都失败了
        print("[录音器] 警告：无可用录音引擎")
        print("[录音器] 将使用模拟录音（仅用于测试）")
        self.audio_engine = 'mock'
    
    def start_recording(self):
        """开始录音"""
        if self.is_recording:
            print("[录音器] 已在录音中")
            return
        
        if self.audio_engine == 'mock':
            print("[录音器] 使用模拟录音模式")
            self.is_recording = True
            self.start_time = time.time()
            return
        
        try:
            if isinstance(self.audio_engine, str) and self.audio_engine == 'sounddevice':
                self._start_recording_sounddevice()
            else:
                self._start_recording_pyaudio()
            
            print("[录音器] 开始录音")
            
        except Exception as e:
            print(f"[录音器] 启动失败: {e}")
            self.is_recording = False
    
    def _start_recording_pyaudio(self):
        """使用PyAudio录音"""
        import pyaudio
        
        # 获取默认输入设备
        try:
            default_input = self.audio_engine.get_default_input_device_info()
            device_index = default_input['index']
            device_name = default_input['name']
            print(f"[录音器] 使用输入设备: {device_name} (索引: {device_index})")
        except Exception as e:
            print(f"[录音器] 无法获取默认输入设备: {e}")
            device_index = None
        
        # 打开音频流
        self.stream = self.audio_engine.open(
            format=pyaudio.paInt16,
            channels=self.channels,
            rate=self.sample_rate,
            input=True,
            input_device_index=device_index,  # 明确指定设备
            frames_per_buffer=self.chunk_size
        )
        
        print(f"[录音器] 音频流已启动 (采样率: {self.sample_rate} Hz)")
        
        # 清空缓冲区
        self.audio_buffer.clear()
        self.buffer_timestamps.clear()
        
        # 记录开始时间
        self.start_time = time.time()
        
        # 启动录音线程
        self.is_recording = True
        self.recording_thread = threading.Thread(target=self._record_loop_pyaudio)
        self.recording_thread.daemon = True
        self.recording_thread.start()
    
    def _start_recording_sounddevice(self):
        """使用sounddevice录音"""
        import sounddevice as sd
        
        # 清空缓冲区
        self.audio_buffer.clear()
        self.buffer_timestamps.clear()
        
        # 记录开始时间
        self.start_time = time.time()
        
        # 启动录音线程
        self.is_recording = True
        self.recording_thread = threading.Thread(target=self._record_loop_sounddevice)
        self.recording_thread.daemon = True
        self.recording_thread.start()
    
    def _record_loop_pyaudio(self):
        """PyAudio录音循环"""
        try:
            while self.is_recording:
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                self.audio_buffer.append(data)
                current_time = time.time() - self.start_time
                self.buffer_timestamps.append(current_time)
        except Exception as e:
            print(f"[录音器] 录音循环错误: {e}")
            self.is_recording = False
    
    def _record_loop_sounddevice(self):
        """sounddevice录音循环"""
        try:
            import sounddevice as sd
            import numpy as np
            
            while self.is_recording:
                # 录制音频
                audio = sd.rec(
                    self.chunk_size,
                    samplerate=self.sample_rate,
                    channels=self.channels,
                    dtype='int16'
                )
                sd.wait()
                
                # 转换为字节
                data = audio.tobytes()
                self.audio_buffer.append(data)
                
                current_time = time.time() - self.start_time
                self.buffer_timestamps.append(current_time)
        except Exception as e:
            print(f"[录音器] 录音循环错误: {e}")
            self.is_recording = False
    
    def stop_recording(self):
        """停止录音"""
        if not self.is_recording:
            return
        
        self.is_recording = False
        
        # 等待录音线程结束
        if self.recording_thread:
            self.recording_thread.join(timeout=2)
        
        # 关闭音频流
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
        
        print("[录音器] 停止录音")
    
    def extract_audio_segment(self, start_time, end_time, output_path):
        """
        提取音频片段
        
        Args:
            start_time: 开始时间（相对秒数）
            end_time: 结束时间（相对秒数）
            output_path: 输出文件路径
            
        Returns:
            bool: 是否成功
        """
        if self.audio_engine == 'mock':
            # 模拟模式：创建空音频文件
            print(f"[录音器] 模拟模式：创建空音频文件 {output_path}")
            try:
                import wave
                with wave.open(output_path, 'wb') as wf:
                    wf.setnchannels(self.channels)
                    wf.setsampwidth(2)
                    wf.setframerate(self.sample_rate)
                    # 写入1秒的静音
                    silence = b'\x00' * (self.sample_rate * 2)
                    wf.writeframes(silence)
                return True
            except Exception as e:
                print(f"[录音器] 创建模拟音频失败: {e}")
                return False
        
        try:
            if not self.audio_buffer or not self.buffer_timestamps:
                print(f"[录音器] 缓冲区为空，无法提取音频")
                return False
            
            # 找到对应时间段的音频数据
            segment_data = []
            
            for i, timestamp in enumerate(self.buffer_timestamps):
                if start_time <= timestamp <= end_time:
                    segment_data.append(self.audio_buffer[i])
            
            if not segment_data:
                print(f"[录音器] 未找到时间段 {start_time:.1f}s - {end_time:.1f}s 的音频数据")
                return False
            
            # 保存为WAV文件
            import wave
            with wave.open(output_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(2)
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(segment_data))
            
            print(f"[录音器] 音频片段已保存: {output_path}")
            return True
            
        except Exception as e:
            print(f"[录音器] 提取音频片段失败: {e}")
            return False
    
    def get_audio_duration(self):
        """获取当前录音时长（秒）"""
        if self.start_time:
            return time.time() - self.start_time
        return 0


# 测试代码
if __name__ == '__main__':
    print("测试音频录制器...")
    
    recorder = AudioRecorder()
    
    print(f"录音引擎: {recorder.audio_engine}")
    
    # 开始录音
    recorder.start_recording()
    
    print("录音5秒...")
    time.sleep(5)
    
    # 提取音频片段
    print("提取音频片段 (1-3秒)...")
    recorder.extract_audio_segment(1.0, 3.0, 'test_segment.wav')
    
    # 停止录音
    recorder.stop_recording()
    
    print("测试完成！")
