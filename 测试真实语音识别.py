#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试真实的语音识别功能
确保能够识别出真实的文字，而不是占位符
"""

import time

print("=" * 70)
print("测试真实语音识别功能")
print("=" * 70)

# 测试1：检查语音识别器
print("\n[测试1] 检查语音识别器...")
print("-" * 70)

from speech_recognizer_simple import SpeechRecognizer

recognizer = SpeechRecognizer()

if recognizer.is_initialized:
    print(f"✅ 语音识别器初始化成功")
    if recognizer.use_vosk:
        print(f"✅ 使用 Vosk (离线)")
    elif recognizer.use_paddle:
        print(f"✅ 使用 PaddleSpeech (离线)")
    else:
        print(f"⚠ 使用 Google (在线)")
else:
    print(f"❌ 语音识别器初始化失败")
    exit(1)

# 测试2：检查音频录制器
print("\n[测试2] 检查音频录制器...")
print("-" * 70)

from audio_recorder_simple import AudioRecorder

recorder = AudioRecorder()
print(f"✅ 音频录制器初始化成功")

# 测试3：检查句子分析器初始化
print("\n[测试3] 检查句子分析器初始化...")
print("-" * 70)

from sentence_analyzer import SentenceAnalyzer

# 正确的初始化方式
analyzer = SentenceAnalyzer(
    audio_recorder=recorder,
    speech_recognizer=recognizer
)

if analyzer.use_real_recognition:
    print(f"✅ 句子分析器使用真实语音识别")
    print(f"   audio_recorder: {analyzer.audio_recorder is not None}")
    print(f"   speech_recognizer: {analyzer.speech_recognizer is not None}")
else:
    print(f"❌ 句子分析器未启用真实识别")
    print(f"   audio_recorder: {analyzer.audio_recorder}")
    print(f"   speech_recognizer: {analyzer.speech_recognizer}")
    exit(1)

# 测试4：模拟句子识别流程
print("\n[测试4] 模拟句子识别流程...")
print("-" * 70)

# 模拟音频指标
audio_metrics = {
    'is_speaking': True,
    'energy': 0.05,
    'pitch': {'current_pitch': 180}
}

facial_metrics = {
    'action_units': {
        'AU4': 0.3,
        'AU12': 0.2,
        'AU15': 0.1,
        'AU23': 0.2
    }
}

current_time = time.time()

# 开始句子
print("模拟：开始说话...")
analyzer.update(audio_metrics, facial_metrics, current_time)

# 持续说话
time.sleep(0.1)
current_time = time.time()
analyzer.update(audio_metrics, facial_metrics, current_time)

# 停止说话
time.sleep(0.1)
audio_metrics['is_speaking'] = False
current_time = time.time() + 1.5  # 模拟1.5秒后
analyzer.update(audio_metrics, facial_metrics, current_time)

# 检查是否有句子
sentences = analyzer.get_all_sentences()
print(f"\n收集到的句子数: {len(sentences)}")

if len(sentences) > 0:
    sentence = sentences[0]
    content = sentence.get('content', '')
    print(f"\n句子内容: \"{content}\"")
    
    if content.startswith('[语句'):
        print(f"❌ 返回的是占位符，不是真实识别结果")
        print(f"   这意味着 use_real_recognition 可能是 False")
        print(f"   或者 _recognize_speech 方法有问题")
    elif content.startswith('['):
        print(f"⚠ 返回的是错误标记: {content}")
        print(f"   可能是识别过程出错了")
    else:
        print(f"✅ 返回的是真实识别结果（或者识别为空）")
else:
    print(f"⚠ 没有收集到句子")
    print(f"   可能是因为模拟的时间太短")

# 测试5：直接测试_recognize_speech方法
print("\n[测试5] 直接测试 _recognize_speech 方法...")
print("-" * 70)

# 检查方法是否存在
if hasattr(analyzer, '_recognize_speech'):
    print(f"✅ _recognize_speech 方法存在")
    
    # 检查use_real_recognition
    print(f"\n关键变量检查:")
    print(f"  use_real_recognition: {analyzer.use_real_recognition}")
    print(f"  audio_recorder: {analyzer.audio_recorder is not None}")
    print(f"  speech_recognizer: {analyzer.speech_recognizer is not None}")
    
    if not analyzer.use_real_recognition:
        print(f"\n❌ 问题找到了！")
        print(f"   use_real_recognition = False")
        print(f"   这会导致 _recognize_speech 直接返回占位符")
        print(f"   而不会调用真实的语音识别")
    else:
        print(f"\n✅ use_real_recognition = True")
        print(f"   应该会调用真实的语音识别")
else:
    print(f"❌ _recognize_speech 方法不存在")

# 测试6：检查GUI初始化
print("\n[测试6] 检查GUI初始化...")
print("-" * 70)

try:
    import inspect
    with open('gui.py', 'r', encoding='utf-8') as f:
        gui_source = f.read()
    
    # 检查__init__中的初始化
    if 'self.sentence_analyzer = SentenceAnalyzer()' in gui_source:
        print(f"⚠ 发现问题：GUI的__init__中创建了无参数的SentenceAnalyzer")
        print(f"   这会导致 use_real_recognition = False")
        print(f"   应该改为 self.sentence_analyzer = None")
    
    # 检查init_analyzers中的初始化
    if 'self.sentence_analyzer = SentenceAnalyzer(' in gui_source:
        print(f"✅ GUI的init_analyzers中正确创建了带参数的SentenceAnalyzer")
    else:
        print(f"❌ GUI的init_analyzers中没有正确创建SentenceAnalyzer")
    
except Exception as e:
    print(f"检查失败: {e}")

print("\n" + "=" * 70)
print("测试完成")
print("=" * 70)

print("""
总结：

如果看到：
  ✅ use_real_recognition = True
  ✅ 句子分析器使用真实语音识别

说明配置正确，应该能识别真实文字。

如果看到：
  ❌ use_real_recognition = False
  ❌ 返回的是占位符

说明初始化有问题，需要修复。

修复方法：
1. 确保 GUI 的 __init__ 中：
   self.sentence_analyzer = None  # 不要创建实例

2. 确保 GUI 的 init_analyzers 中：
   self.sentence_analyzer = SentenceAnalyzer(
       audio_recorder=self.audio_recorder,
       speech_recognizer=self.speech_recognizer
   )

3. 重启系统测试
""")
