#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试句子检测逻辑
不使用真实音频，只测试状态机逻辑
"""

import time
from sentence_analyzer import SentenceAnalyzer

print("=" * 70)
print("测试句子检测逻辑")
print("=" * 70)

# 创建句子分析器（不使用真实识别）
analyzer = SentenceAnalyzer()

print(f"\n静默阈值: {analyzer.silence_threshold} 秒")
print(f"初始状态: is_speaking={analyzer.is_speaking}, current_sentence={analyzer.current_sentence}\n")

# 模拟场景
current_time = time.time()

print("=" * 70)
print("场景 1: 开始说话")
print("=" * 70)

# 帧 1: 开始说话
audio_metrics = {'is_speaking': True, 'energy': 0.05, 'pitch': {'current_pitch': 150}}
facial_metrics = {'action_units': {}}
analyzer.update(audio_metrics, facial_metrics, current_time)
print(f"状态: is_speaking={analyzer.is_speaking}, current_sentence={analyzer.current_sentence is not None}")
print(f"句子数量: {len(analyzer.sentences)}\n")

# 帧 2-10: 持续说话 (1秒)
for i in range(1, 11):
    current_time += 0.1
    audio_metrics = {'is_speaking': True, 'energy': 0.05, 'pitch': {'current_pitch': 150 + i}}
    analyzer.update(audio_metrics, facial_metrics, current_time)

print(f"说话 1 秒后...")
print(f"状态: is_speaking={analyzer.is_speaking}, current_sentence={analyzer.current_sentence is not None}")
print(f"句子数量: {len(analyzer.sentences)}\n")

print("=" * 70)
print("场景 2: 停止说话")
print("=" * 70)

# 帧 11: 停止说话
current_time += 0.1
audio_metrics = {'is_speaking': False, 'energy': 0.01, 'pitch': {'current_pitch': 0}}
analyzer.update(audio_metrics, facial_metrics, current_time)
print(f"状态: is_speaking={analyzer.is_speaking}, current_sentence={analyzer.current_sentence is not None}")
print(f"silence_start: {hasattr(analyzer, 'silence_start')}")
print(f"句子数量: {len(analyzer.sentences)}\n")

print("=" * 70)
print("场景 3: 持续静默 (0.5秒)")
print("=" * 70)

# 帧 12-16: 持续静默 (0.5秒)
for i in range(5):
    current_time += 0.1
    audio_metrics = {'is_speaking': False, 'energy': 0.01, 'pitch': {'current_pitch': 0}}
    analyzer.update(audio_metrics, facial_metrics, current_time)
    if hasattr(analyzer, 'silence_start'):
        silence_duration = current_time - analyzer.silence_start
        print(f"  帧 {12+i}: 静默时长 {silence_duration:.2f}秒")

print(f"\n状态: is_speaking={analyzer.is_speaking}, current_sentence={analyzer.current_sentence is not None}")
print(f"句子数量: {len(analyzer.sentences)}\n")

print("=" * 70)
print("场景 4: 继续静默 (再 0.6秒，总共 1.1秒)")
print("=" * 70)

# 帧 17-22: 继续静默 (0.6秒)
for i in range(6):
    current_time += 0.1
    audio_metrics = {'is_speaking': False, 'energy': 0.01, 'pitch': {'current_pitch': 0}}
    analyzer.update(audio_metrics, facial_metrics, current_time)
    if hasattr(analyzer, 'silence_start'):
        silence_duration = current_time - analyzer.silence_start
        print(f"  帧 {17+i}: 静默时长 {silence_duration:.2f}秒")

print(f"\n状态: is_speaking={analyzer.is_speaking}, current_sentence={analyzer.current_sentence is not None}")
print(f"句子数量: {len(analyzer.sentences)}")

if len(analyzer.sentences) > 0:
    print("\n✅ 成功！句子被检测到了")
    sentence = list(analyzer.sentences)[0]
    print(f"   时长: {sentence['duration']:.1f}秒")
    print(f"   内容: {sentence['content']}")
else:
    print("\n❌ 失败！句子没有被检测到")
    print(f"   当前句子: {analyzer.current_sentence is not None}")
    print(f"   is_speaking: {analyzer.is_speaking}")
    print(f"   silence_start: {hasattr(analyzer, 'silence_start')}")

print("\n" + "=" * 70)
print("测试完成")
print("=" * 70)

input("\n按任意键退出...")
