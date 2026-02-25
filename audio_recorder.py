"""
实时音频录制模块
支持实时录音、音频分段保存、音频截取
"""

import pyaudio
import wave
import threading
import time
import os
from collections import deque
import numpy as np


class AudioRecorder:
    """实时音频录制器"""
    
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
        self.format = pyaudio.paInt16
        
        # 音频流
        self.audio = None
        self.stream = None
        
        # 录音状态
        self.is_recording = False
        self.recording_thread = None
        
        # 音频缓冲区（保存最近5分钟的音频）
        max_buffer_size = int(sample_rate * 60 * 5 / chunk_size)  # 5分钟
        self.audio_buffer = deque(maxlen=max_buffer_size)
        
        # 时间戳记录
        self.start_time = None
        self.buffer_timestamps = deque(maxlen=max_buffer_size)
        
        # 音频片段保存目录
        self.audio_segments_dir = 'audio_segments'
        if not os.path.exists(self.audio_segments_dir):
            os.makedirs(self.audio_segments_dir)
        
        print("[录音器] 初始化完成")
    
    def start_recording(self):
        """开始录音"""
        if self.is_recording:
            print("[录音器] 已在录音中")
            return
        
        try:
            # 初始化PyAudio
            self.audio = pyaudio.PyAudio()
            
            # 打开音频流
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size
            )
            
            # 清空缓冲区
            self.audio_buffer.clear()
            self.buffer_timestamps.clear()
            
            # 记录开始时间
            self.start_time = time.time()
            
            # 启动录音线程
            self.is_recording = True
            self.recording_thread = threading.Thread(target=self._record_loop)
            self.recording_thread.daemon = True
            self.recording_thread.start()
            
            print("[录音器] 开始录音")
            
        except Exception as e:
            print(f"[录音器] 启动失败: {e}")
            self.is_recording = False
    
    def _record_loop(self):
        """录音循环（在独立线程中运行）"""
        try:
            while self.is_recording:
                # 读取音频数据
                data = self.stream.read(self.chunk_size, exception_on_overflow=False)
                
                # 保存到缓冲区
                self.audio_buffer.append(data)
                
                # 记录时间戳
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
        
        if self.audio:
            self.audio.terminate()
        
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
            with wave.open(output_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(self.audio.get_sample_size(self.format))
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(segment_data))
            
            print(f"[录音器] 音频片段已保存: {output_path}")
            return True
            
        except Exception as e:
            print(f"[录音器] 提取音频片段失败: {e}")
            return False
    
    def save_full_recording(self, output_path):
        """
        保存完整录音
        
        Args:
            output_path: 输出文件路径
            
        Returns:
            bool: 是否成功
        """
        try:
            if not self.audio_buffer:
                print("[录音器] 缓冲区为空，无法保存")
                return False
            
            # 保存为WAV文件
            with wave.open(output_path, 'wb') as wf:
                wf.setnchannels(self.channels)
                wf.setsampwidth(2)  # 16-bit
                wf.setframerate(self.sample_rate)
                wf.writeframes(b''.join(self.audio_buffer))
            
            print(f"[录音器] 完整录音已保存: {output_path}")
            return True
            
        except Exception as e:
            print(f"[录音器] 保存录音失败: {e}")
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
    
    # 开始录音
    recorder.start_recording()
    
    print("录音5秒...")
    time.sleep(5)
    
    # 提取音频片段
    print("提取音频片段 (1-3秒)...")
    recorder.extract_audio_segment(1.0, 3.0, 'test_segment.wav')
    
    # 停止录音
    recorder.stop_recording()
    
    # 保存完整录音
    recorder.save_full_recording('test_full.wav')
    
    print("测试完成！")
