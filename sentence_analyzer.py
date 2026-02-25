"""
逐句语音分析模块
记录每句话的时间、内容和情绪
集成PaddleSpeech实时语音识别
"""

from collections import deque
import time
from typing import Dict, List, Optional
import numpy as np


class SentenceAnalyzer:
    """逐句语音分析器"""
    
    def __init__(self, audio_recorder=None, speech_recognizer=None):
        """
        初始化
        
        Args:
            audio_recorder: 音频录制器实例
            speech_recognizer: 语音识别器实例
        """
        self.sentences = deque(maxlen=1000)  # 存储所有句子
        self.current_sentence = None  # 当前正在说的句子
        self.sentence_start_time = None
        self.is_speaking = False
        self.silence_threshold = 1.0  # 静默超过1秒认为句子结束
        self.last_speech_time = None
        self.silence_start = None  # 静默开始时间
        
        # 语音识别相关
        self.audio_recorder = audio_recorder
        self.speech_recognizer = speech_recognizer
        self.use_real_recognition = (audio_recorder is not None and speech_recognizer is not None)
        
        if self.use_real_recognition:
            print("[句子分析器] 已启用真实语音识别")
        else:
            print("[句子分析器] 使用模拟语音内容（未提供录音器或识别器）")
        
    def update(self, audio_metrics: Dict, facial_metrics: Dict, timestamp: float):
        """
        更新分析
        
        Args:
            audio_metrics: 音频指标
            facial_metrics: 面部指标
            timestamp: 当前时间戳
        """
        is_speaking_now = audio_metrics.get('is_speaking', False)
        energy = audio_metrics.get('energy', 0)
        
        # 安全获取 pitch，处理 None 的情况
        pitch_data = audio_metrics.get('pitch', {})
        if pitch_data is None:
            pitch_data = {}
        pitch = pitch_data.get('current_pitch', 0) if isinstance(pitch_data, dict) else 0
        
        # 检测说话开始
        if is_speaking_now and not self.is_speaking:
            self._start_sentence(timestamp, pitch, energy)
            self.last_speech_time = timestamp
        
        # 更新当前句子信息
        elif is_speaking_now and self.is_speaking:
            self.last_speech_time = timestamp
            if self.current_sentence:
                self.current_sentence['pitch_values'].append(pitch)
                self.current_sentence['energy_values'].append(energy)
        
        # 检测说话结束（修复：在静默时检查静默时长）
        elif not is_speaking_now and self.is_speaking:
            # 刚停止说话，记录静默开始时间
            self.silence_start = timestamp
        
        # 持续静默，检查是否超过阈值
        elif not is_speaking_now and not self.is_speaking:
            if self.current_sentence and hasattr(self, 'silence_start'):
                silence_duration = timestamp - self.silence_start
                print(f"[调试] 静默中... 时长: {silence_duration:.2f}秒 (阈值: {self.silence_threshold}秒)")
                if silence_duration >= self.silence_threshold:
                    # 静默时间足够长，结束句子
                    print(f"[调试] 静默时长达到阈值，结束句子")
                    self._end_sentence(timestamp, audio_metrics, facial_metrics)
                    delattr(self, 'silence_start')  # 清除静默开始时间
        
        self.is_speaking = is_speaking_now
    
    def _start_sentence(self, timestamp: float, pitch: float, energy: float):
        """开始新句子"""
        self.sentence_start_time = timestamp
        self.current_sentence = {
            'start_time': timestamp,
            'start_time_str': time.strftime('%H:%M:%S', time.localtime(timestamp)),
            'pitch_values': [pitch] if pitch > 0 else [],
            'energy_values': [energy],
            'facial_expressions': []
        }
        print(f"[句子开始] {self.current_sentence['start_time_str']}")
    
    def _end_sentence(self, timestamp: float, audio_metrics: Dict, facial_metrics: Dict):
        """结束当前句子"""
        print(f"[调试] _end_sentence 被调用")
        if not self.current_sentence:
            print(f"[调试] 没有当前句子，返回")
            return
        
        print(f"[调试] 开始处理句子结束...")
        duration = timestamp - self.current_sentence['start_time']
        
        # 计算平均指标
        pitch_values = self.current_sentence['pitch_values']
        energy_values = self.current_sentence['energy_values']
        
        avg_pitch = np.mean(pitch_values) if pitch_values else 0
        avg_energy = np.mean(energy_values) if energy_values else 0
        pitch_std = np.std(pitch_values) if len(pitch_values) > 1 else 0
        
        # 分析情绪
        emotion = self._analyze_emotion(avg_pitch, pitch_std, avg_energy, facial_metrics)
        
        # 检测异常
        abnormalities = self._detect_abnormalities(
            avg_pitch, pitch_std, avg_energy, 
            audio_metrics, facial_metrics
        )
        
        # 获取语音内容
        content = self._recognize_speech(self.current_sentence['start_time'], timestamp)
        
        # 保存句子信息
        sentence_info = {
            'index': len(self.sentences) + 1,
            'start_time': self.current_sentence['start_time'],
            'end_time': timestamp,
            'start_time_str': self.current_sentence['start_time_str'],
            'end_time_str': time.strftime('%H:%M:%S', time.localtime(timestamp)),
            'duration': duration,
            'content': content,
            'emotion': emotion,
            'avg_pitch': avg_pitch,
            'pitch_std': pitch_std,
            'avg_energy': avg_energy,
            'abnormalities': abnormalities
        }
        
        self.sentences.append(sentence_info)
        
        print(f"[句子结束] {sentence_info['end_time_str']} | "
              f"时长: {duration:.1f}秒 | 内容: \"{content}\" | 情绪: {emotion} | "
              f"异常: {', '.join(abnormalities) if abnormalities else '无'}")
        
        self.current_sentence = None
    
    def _analyze_emotion(self, avg_pitch: float, pitch_std: float, 
                        avg_energy: float, facial_metrics: Dict) -> str:
        """
        分析情绪
        
        Args:
            avg_pitch: 平均音调
            pitch_std: 音调标准差
            avg_energy: 平均能量
            facial_metrics: 面部指标
            
        Returns:
            str: 情绪标签
        """
        # 获取面部AU
        action_units = facial_metrics.get('action_units', {})
        au4 = action_units.get('AU4', 0)  # 眉头紧锁
        au12 = action_units.get('AU12', 0)  # 微笑
        au15 = action_units.get('AU15', 0)  # 嘴角下拉
        au23 = action_units.get('AU23', 0)  # 嘴唇紧抿
        
        # 综合判断情绪
        if au12 > 0.5 and avg_energy > 0.04:
            return '愉快'
        elif au4 > 0.5 or au23 > 0.5:
            if avg_pitch > 180:
                return '紧张'
            else:
                return '焦虑'
        elif au15 > 0.4:
            return '悲伤'
        elif avg_pitch > 180 and pitch_std > 20:
            return '激动'
        elif avg_energy < 0.03:
            return '平静'
        else:
            return '中性'
    
    def _recognize_speech(self, start_time: float, end_time: float) -> str:
        """
        识别语音内容
        
        Args:
            start_time: 开始时间戳
            end_time: 结束时间戳
            
        Returns:
            str: 识别的文本内容
        """
        if not self.use_real_recognition:
            # 使用占位符
            return f'[语句 {len(self.sentences) + 1}]'
        
        try:
            # 提取音频片段
            import tempfile
            import os
            
            temp_audio = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            temp_path = temp_audio.name
            temp_audio.close()
            
            # 从录音器提取音频片段
            success = self.audio_recorder.extract_audio_segment(
                start_time, 
                end_time, 
                temp_path
            )
            
            if not success:
                print(f"[句子分析器] 提取音频失败")
                return '[无法提取音频]'
            
            # 语音识别（设置超时）
            import threading
            result_container = [None]
            error_container = [None]
            
            def recognize_with_timeout():
                try:
                    result_container[0] = self.speech_recognizer.recognize_audio_file(temp_path)
                except Exception as e:
                    error_container[0] = str(e)
            
            # 启动识别线程
            thread = threading.Thread(target=recognize_with_timeout)
            thread.daemon = True
            thread.start()
            
            # 等待最多10秒
            thread.join(timeout=10)
            
            # 删除临时文件
            try:
                os.remove(temp_path)
            except:
                pass
            
            # 检查结果
            if thread.is_alive():
                print(f"[句子分析器] 语音识别超时（>10秒），使用占位符")
                return '[识别超时]'
            
            if error_container[0]:
                print(f"[句子分析器] 语音识别错误: {error_container[0]}")
                return '[识别失败]'
            
            if result_container[0]:
                return result_container[0]
            else:
                return '[无法识别]'
                
        except Exception as e:
            print(f"[句子分析器] 语音识别错误: {e}")
            return '[识别异常]'
    
    def _detect_abnormalities(self, avg_pitch: float, pitch_std: float,
                             avg_energy: float, audio_metrics: Dict,
                             facial_metrics: Dict) -> List[str]:
        """
        检测异常
        
        Returns:
            List[str]: 异常列表
        """
        abnormalities = []
        
        # 音调异常
        if avg_pitch > 200:
            abnormalities.append('音调过高')
        elif avg_pitch < 100 and avg_pitch > 0:
            abnormalities.append('音调过低')
        
        # 音调变化异常
        if pitch_std > 30:
            abnormalities.append('音调波动大')
        elif pitch_std < 5 and avg_pitch > 0:
            abnormalities.append('音调平坦')
        
        # 能量异常
        if avg_energy > 0.06:
            abnormalities.append('音量过大')
        elif avg_energy < 0.02:
            abnormalities.append('音量过小')
        
        # 停顿异常
        pause_stats = audio_metrics.get('pause', {})
        if pause_stats.get('max_pause_duration', 0) > 2.0:
            abnormalities.append('长时间停顿')
        
        # 面部表情异常
        action_units = facial_metrics.get('action_units', {})
        if action_units.get('AU4', 0) > 0.6:
            abnormalities.append('眉头紧锁')
        if action_units.get('AU23', 0) > 0.5:
            abnormalities.append('嘴唇紧抿')
        
        return abnormalities
    
    def get_all_sentences(self) -> List[Dict]:
        """获取所有句子"""
        return list(self.sentences)
    
    def get_sentence_count(self) -> int:
        """获取句子数量"""
        return len(self.sentences)
    
    def get_emotion_statistics(self) -> Dict:
        """获取情绪统计"""
        if not self.sentences:
            return {
                'counts': {},
                'percentages': {},
                'total': 0
            }
        
        emotions = [s['emotion'] for s in self.sentences]
        emotion_counts = {}
        for emotion in emotions:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        total = len(emotions)
        emotion_percentages = {
            emotion: (count / total) * 100
            for emotion, count in emotion_counts.items()
        }
        
        return {
            'counts': emotion_counts,
            'percentages': emotion_percentages,
            'total': total
        }
    
    def reset(self):
        """重置"""
        self.sentences.clear()
        self.current_sentence = None
        self.sentence_start_time = None
        self.is_speaking = False
        self.last_speech_time = None
        self.silence_start = None


if __name__ == '__main__':
    # 测试
    analyzer = SentenceAnalyzer()
    
    # 模拟几句话
    current_time = time.time()
    
    # 第一句话
    for i in range(30):
        audio_metrics = {
            'is_speaking': True,
            'energy': 0.04,
            'pitch': {'current_pitch': 150 + i}
        }
        facial_metrics = {'action_units': {'AU4': 0.3, 'AU12': 0.5}}
        analyzer.update(audio_metrics, facial_metrics, current_time + i * 0.1)
    
    # 停顿
    for i in range(15):
        audio_metrics = {'is_speaking': False, 'energy': 0.01, 'pitch': {'current_pitch': 0}}
        facial_metrics = {'action_units': {}}
        analyzer.update(audio_metrics, facial_metrics, current_time + 3 + i * 0.1)
    
    # 第二句话
    for i in range(40):
        audio_metrics = {
            'is_speaking': True,
            'energy': 0.05,
            'pitch': {'current_pitch': 180 + i * 0.5}
        }
        facial_metrics = {'action_units': {'AU4': 0.7, 'AU23': 0.6}}
        analyzer.update(audio_metrics, facial_metrics, current_time + 5 + i * 0.1)
    
    # 停顿结束
    for i in range(15):
        audio_metrics = {'is_speaking': False, 'energy': 0.01, 'pitch': {'current_pitch': 0}}
        facial_metrics = {'action_units': {}}
        analyzer.update(audio_metrics, facial_metrics, current_time + 9 + i * 0.1)
    
    print("\n=== 句子列表 ===")
    for sentence in analyzer.get_all_sentences():
        print(f"\n句子 {sentence['index']}:")
        print(f"  时间: {sentence['start_time_str']} - {sentence['end_time_str']}")
        print(f"  时长: {sentence['duration']:.1f}秒")
        print(f"  情绪: {sentence['emotion']}")
        print(f"  平均音调: {sentence['avg_pitch']:.1f}Hz")
        print(f"  异常: {', '.join(sentence['abnormalities']) if sentence['abnormalities'] else '无'}")
    
    print("\n=== 情绪统计 ===")
    stats = analyzer.get_emotion_statistics()
    for emotion, percentage in stats['percentages'].items():
        print(f"  {emotion}: {percentage:.1f}%")
