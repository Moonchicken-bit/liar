#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试句子检测功能
检查为什么句子没有被检测到
"""

import time
from audio_analyzer import AudioAnalyzer
from sentence_analyzer import SentenceAnalyzer
from audio_recorder_simple import AudioRecorder
from speech_recognizer_simple import SpeechRecognizer

print("=" * 70)
print("调试句子检测功能")
print("=" * 70)

# 初始化组件
print("\n[1] 初始化组件...")
audio_analyzer = AudioAnalyzer()
recorder = AudioRecorder()
recognizer = SpeechRecognizer()
sentence_analyzer = SentenceAnalyzer(recorder, recognizer)

print(f"✅ 组件初始化完成")
print(f"   sentence_analyzer.use_real_recognition: {sentence_analyzer.use_real_recognition}")

# 模拟分析循环
print("\n[2] 模拟分析循环...")
print("   模拟10秒的分析，检查句子检测...")

start_time = time.time()
frame_count = 0
sentence_start_detected = False
sentence_end_detected = False

for i in range(100):  # 模拟100帧，约3秒
    # 分析音频
    audio_metrics = audio_analyzer.analyze_audio_chunk()
    
    # 获取关键信息
    is_speaking = audio_metrics.get('is_speaking', False)
    energy = audio_metrics.get('energy', 0)
    
    # 打印前10帧的信息
    if i < 10:
        print(f"   帧 {i}: is_speaking={is_speaking}, energy={energy:.4f}")
    
    # 检测句子
    current_time = time.time()
    facial_metrics = {'action_units': {}}  # 模拟面部指标
    
    sentence_analyzer.update(audio_metrics, facial_metrics, current_time)
    
    # 检查是否检测到句子开始
    if sentence_analyzer.current_sentence and not sentence_start_detected:
        print(f"\n✅ 检测到句子开始！")
        print(f"   时间: {sentence_analyzer.current_sentence['start_time_str']}")
        sentence_start_detected = True
    
    # 检查是否有完成的句子
    sentence_count = len(sentence_analyzer.sentences)
    if sentence_count > 0 and not sentence_end_detected:
        print(f"\n✅ 检测到句子结束！")
        print(f"   句子数: {sentence_count}")
        sentence = list(sentence_analyzer.sentences)[0]
        print(f"   内容: \"{sentence.get('content', '')}\"")
        sentence_end_detected = True
    
    time.sleep(0.03)  # 模拟30FPS
    frame_count += 1

# 结果
print(f"\n[3] 检测结果...")
print(f"   总帧数: {frame_count}")
print(f"   句子开始检测: {'✅ 是' if sentence_start_detected else '❌ 否'}")
print(f"   句子结束检测: {'✅ 是' if sentence_end_detected else '❌ 否'}")
print(f"   最终句子数: {len(sentence_analyzer.sentences)}")

# 分析问题
print(f"\n[4] 问题分析...")

if not sentence_start_detected:
    print(f"❌ 没有检测到句子开始")
    print(f"   可能原因：")
    print(f"   1. is_speaking 一直是 False")
    print(f"   2. 麦克风没有输入")
    print(f"   3. 能量阈值太高")
    print(f"   4. 音频分析器有问题")
    
    # 检查音频分析器
    print(f"\n   检查音频分析器状态：")
    print(f"   - is_speaking: {audio_analyzer.is_speaking}")
    print(f"   - 能量阈值: {audio_analyzer.energy_threshold}")
    
    # 手动测试能量检测
    print(f"\n   手动测试能量检测：")
    for i in range(5):
        audio_metrics = audio_analyzer.analyze_audio_chunk()
        is_speaking = audio_metrics.get('is_speaking', False)
        energy = audio_metrics.get('energy', 0)
        print(f"   测试 {i+1}: is_speaking={is_speaking}, energy={energy:.4f}")
        time.sleep(0.1)

elif not sentence_end_detected:
    print(f"⚠ 检测到句子开始，但没有结束")
    print(f"   可能原因：")
    print(f"   1. 静默时间不够（需要 >{sentence_analyzer.silence_threshold}秒）")
    print(f"   2. is_speaking 没有变回 False")
    print(f"   3. 句子一直在持续")

else:
    print(f"✅ 句子检测正常工作！")
    print(f"   句子数: {len(sentence_analyzer.sentences)}")
    if len(sentence_analyzer.sentences) > 0:
        sentence = list(sentence_analyzer.sentences)[0]
        print(f"   第一句内容: \"{sentence.get('content', '')}\"")
        print(f"   情绪: {sentence.get('emotion', '')}")
        print(f"   时长: {sentence.get('duration', 0):.1f}秒")

print("\n" + "=" * 70)
print("调试完成")
print("=" * 70)

print("""
总结：

如果看到：
  ❌ 没有检测到句子开始
  
说明问题在于：
  - is_speaking 一直是 False
  - 需要检查麦克风输入
  - 需要检查能量阈值设置

如果看到：
  ✅ 检测到句子开始
  ❌ 没有检测到句子结束
  
说明问题在于：
  - 静默检测有问题
  - 需要调整 silence_threshold

如果看到：
  ✅ 句子检测正常工作
  
说明句子检测功能正常，问题可能在于：
  - GUI 没有正确调用 update
  - GUI 没有正确显示结果
  - 或者实际使用时麦克风没有输入

建议：
1. 检查麦克风是否正常工作
2. 在系统设置中测试麦克风
3. 确保麦克风音量足够大
4. 说话时要清晰，声音要大
5. 查看"语音分析"选项卡的能量图表
""")
