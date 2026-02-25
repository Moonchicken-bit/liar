import numpy as np
import time
from collections import deque
import re

class VoiceAnalysis:
    def __init__(self):
        # 声学特征历史
        self.pitch_history = deque(maxlen=300)  # 10秒的音高历史 (30fps)
        self.amplitude_history = deque(maxlen=300)  # 振幅历史
        self.speech_rate_history = deque(maxlen=10)  # 语速历史 (每秒词数)
        
        # 语言内容分析
        self.transcribed_text = ""
        self.filler_words = ["嗯", "啊", "这个", "就是", "那个", "其实"]
        self.filler_count = 0
        self.word_count = 0
        self.pause_count = 0
        
        # 上次更新时间
        self.last_update_time = time.time()
        self.last_word_time = time.time()
        
        # 模拟数据生成参数
        self.base_pitch = 220  # 基础音高 (Hz)
        self.pitch_variation = 20  # 音高变化范围
        self.base_amplitude = 0.7  # 基础振幅
        self.amplitude_variation = 0.2  # 振幅变化范围
        
        # 可疑状态标志
        self.is_suspicious = False
        self.suspicion_factors = []
    
    def analyze_audio_features(self, audio_data=None):
        """分析音频特征 (如果没有实际音频数据，则生成模拟数据)"""
        current_time = time.time()
        
        if audio_data is None:
            # 生成模拟数据
            # 使用时间作为随机种子，使得每次调用生成不同的值
            np.random.seed(int(current_time * 1000) % 10000)
            
            # 生成模拟音高 (添加正弦波变化使其更自然)
            pitch = self.base_pitch + self.pitch_variation * np.sin(current_time) + np.random.normal(0, 5)
            
            # 生成模拟振幅
            amplitude = self.base_amplitude + self.amplitude_variation * np.random.random()
            
            # 模拟语速 (每秒词数)
            speech_rate = 3.0 + np.random.normal(0, 0.5)
            
            # 如果设置为可疑状态，改变模拟数据特征
            if self.is_suspicious:
                # 增加音高变化
                pitch += 30 * np.sin(current_time * 2)
                
                # 降低振幅
                amplitude *= 0.7
                
                # 降低语速
                speech_rate *= 0.7
        else:
            # 实际音频处理代码将在这里
            # 使用librosa或pyAudioAnalysis等库分析真实音频
            pitch = 0
            amplitude = 0
            speech_rate = 0
        
        # 更新历史记录
        self.pitch_history.append(pitch)
        self.amplitude_history.append(amplitude)
        
        # 每秒更新一次语速
        if current_time - self.last_word_time >= 1.0:
            self.speech_rate_history.append(speech_rate)
            self.last_word_time = current_time
        
        return {
            "pitch": float(pitch),
            "amplitude": float(amplitude),
            "speech_rate": float(speech_rate)
        }
    
    def analyze_speech_content(self, text=None):
        """分析语音内容 (如果没有实际文本，则生成模拟数据)"""
        current_time = time.time()
        
        if text is None:
            # 不更新转录文本，仅返回当前状态
            pass
        else:
            # 更新转录文本
            self.transcribed_text += text
            
            # 计算词数
            words = re.findall(r'\w+', text)
            self.word_count += len(words)
            
            # 计算填充词
            for filler in self.filler_words:
                self.filler_count += text.count(filler)
            
            # 检测停顿 (用...表示)
            self.pause_count += text.count('...')
        
        # 计算填充词密度
        filler_density = self.filler_count / max(1, self.word_count)
        
        # 计算停顿频率 (每100词)
        pause_frequency = (self.pause_count / max(1, self.word_count)) * 100
        
        # 计算语言复杂性 (简单实现：平均词长)
        if self.transcribed_text:
            words = re.findall(r'\w+', self.transcribed_text)
            avg_word_length = sum(len(word) for word in words) / max(1, len(words))
        else:
            avg_word_length = 0
        
        # 如果设置为可疑状态，模拟可疑的语言特征
        if self.is_suspicious:
            # 增加填充词密度
            filler_density *= 1.5
            
            # 增加停顿频率
            pause_frequency *= 1.5
            
            # 降低语言复杂性
            avg_word_length *= 0.8
        
        return {
            "filler_density": float(filler_density),
            "pause_frequency": float(pause_frequency),
            "language_complexity": float(avg_word_length),
            "transcribed_text": self.transcribed_text[-100:] if len(self.transcribed_text) > 100 else self.transcribed_text  # 只返回最近的100个字符
        }
    
    def calculate_pitch_std(self):
        """计算音高标准差"""
        return float(np.std(list(self.pitch_history))) if self.pitch_history else 0
    
    def calculate_speech_rate_variation(self):
        """计算语速变化系数"""
        if len(self.speech_rate_history) < 2:
            return 0
        
        # 计算变异系数 (标准差/平均值)
        std = np.std(list(self.speech_rate_history))
        mean = np.mean(list(self.speech_rate_history))
        
        return float(std / mean) if mean > 0 else 0
    
    def set_suspicious(self, is_suspicious, factor=None):
        """设置可疑状态，用于模拟数据生成"""
        self.is_suspicious = is_suspicious
        if factor and is_suspicious:
            self.suspicion_factors.append(factor)
        elif not is_suspicious:
            self.suspicion_factors = []
    
    def analyze(self, audio_data=None, text=None):
        """分析语音数据"""
        # 分析声学特征
        acoustic_features = self.analyze_audio_features(audio_data)
        
        # 分析语音内容
        content_analysis = self.analyze_speech_content(text)
        
        # 计算高级指标
        pitch_std = self.calculate_pitch_std()
        speech_rate_variation = self.calculate_speech_rate_variation()
        
        # 可疑性评估
        is_suspicious = False
        suspicion_factors = []
        
        # 音高变化异常
        if pitch_std > 30:
            is_suspicious = True
            suspicion_factors.append("音高变化异常")
        
        # 语速变化异常
        if speech_rate_variation > 0.3:
            is_suspicious = True
            suspicion_factors.append("语速变化异常")
        
        # 填充词密度高
        if content_analysis["filler_density"] > 0.15:
            is_suspicious = True
            suspicion_factors.append("填充词使用频繁")
        
        # 停顿频率高
        if content_analysis["pause_frequency"] > 10:
            is_suspicious = True
            suspicion_factors.append("停顿频率异常")
        
        # 更新可疑状态 (用于下次模拟数据生成)
        self.set_suspicious(is_suspicious, suspicion_factors[0] if suspicion_factors else None)
        
        return {
            "pitch": acoustic_features["pitch"],
            "amplitude": acoustic_features["amplitude"],
            "speech_rate": acoustic_features["speech_rate"],
            "pitch_std": pitch_std,
            "speech_rate_variation": speech_rate_variation,
            "filler_density": content_analysis["filler_density"],
            "pause_frequency": content_analysis["pause_frequency"],
            "language_complexity": content_analysis["language_complexity"],
            "transcribed_text": content_analysis["transcribed_text"],
            "pitch_values": [float(p) for p in list(self.pitch_history)],
            "amplitude_values": [float(a) for a in list(self.amplitude_history)],
            "is_suspicious": is_suspicious,
            "suspicion_factors": suspicion_factors
        }
