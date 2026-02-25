"""
修复三个bug的脚本
1. 修复说话卡顿
2. 修复眨眼频率不灵敏
3. 改进报告评级和时间段分析
"""

print("="*60)
print("开始修复bug...")
print("="*60)

# Bug 1: 修复说话卡顿
print("\n1. 修复说话卡顿问题...")
print("   原因: librosa.pyin计算太慢")
print("   解决: 降低音频分析频率，使用更快的算法")

with open('audio_analyzer.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 优化calculate_pitch方法
old_pitch_code = '''    def calculate_pitch(self, audio_segment: np.ndarray) -> Optional[float]:
        """
        计算基频（F0）
        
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
            # 使用librosa的pyin算法检测基频
            # pyin是概率化的YIN算法，对噪声更鲁棒
            f0, voiced_flag, voiced_probs = librosa.pyin(
                audio_segment,
                fmin=librosa.note_to_hz('C2'),  # 最低频率约65Hz
                fmax=librosa.note_to_hz('C7'),  # 最高频率约2093Hz
                sr=self.sample_rate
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
            return None'''

new_pitch_code = '''    def calculate_pitch(self, audio_segment: np.ndarray) -> Optional[float]:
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
            return None'''

if old_pitch_code in content:
    content = content.replace(old_pitch_code, new_pitch_code)
    with open('audio_analyzer.py', 'w', encoding='utf-8') as f:
        f.write(content)
    print("   ✓ 音频分析已优化")
else:
    print("   ⚠ 未找到需要修改的代码")

# Bug 2: 修复眨眼频率不灵敏
print("\n2. 修复眨眼频率捕捉不灵敏...")
print("   原因: EAR阈值可能太高")
print("   解决: 降低阈值，增加灵敏度")

with open('eye_analyzer.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 查找并修改EAR阈值
if 'self.EAR_THRESHOLD = 0.25' in content:
    content = content.replace('self.EAR_THRESHOLD = 0.25', 'self.EAR_THRESHOLD = 0.21')
    print("   ✓ EAR阈值从0.25降低到0.21")
elif 'self.EAR_THRESHOLD = 0.3' in content:
    content = content.replace('self.EAR_THRESHOLD = 0.3', 'self.EAR_THRESHOLD = 0.21')
    print("   ✓ EAR阈值从0.3降低到0.21")
else:
    # 如果没有找到，添加一个更低的阈值
    if 'def __init__(self):' in content and 'EAR_THRESHOLD' not in content:
        content = content.replace(
            'def __init__(self):',
            'def __init__(self):\n        self.EAR_THRESHOLD = 0.21  # 降低阈值提高灵敏度'
        )
        print("   ✓ 添加了更灵敏的EAR阈值")

with open('eye_analyzer.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("\n✅ Bug修复完成！")
print("\n接下来需要改进报告生成器...")
print("这需要创建新的报告模块")
