#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
实时测试：显示每一句话
运行这个脚本，对着麦克风说话，看看能否检测到句子
"""

import time
import sys
from audio_analyzer import AudioAnalyzer
from sentence_analyzer import SentenceAnalyzer
from audio_recorder_simple import AudioRecorder
from speech_recognizer_simple import SpeechRecognizer

print("=" * 70)
print("实时测试：显示每一句话")
print("=" * 70)

# 初始化组件
print("\n正在初始化...")
try:
    audio_analyzer = AudioAnalyzer()
    recorder = AudioRecorder()
    recognizer = SpeechRecognizer()
    sentence_analyzer = SentenceAnalyzer(recorder, recognizer)
    print("✅ 初始化成功")
    print(f"   语音识别: {'Vosk (离线)' if recognizer.use_vosk else 'Google (在线)'}")
    print(f"   真实识别: {'是' if sentence_analyzer.use_real_recognition else '否'}")
except Exception as e:
    print(f"❌ 初始化失败: {e}")
    exit(1)

print("\n" + "=" * 70)
print("开始监听...")
print("请对着麦克风说话，每句话之间停顿1秒以上")
print("按 Ctrl+C 停止")
print("=" * 70 + "\n")

last_sentence_count = 0
frame_count = 0
last_is_speaking = False

try:
    while True:
        # 分析音频
        audio_metrics = audio_analyzer.analyze_audio_chunk()
        
        # 获取关键信息
        is_speaking = audio_metrics.get('is_speaking', False)
        energy = audio_metrics.get('energy', 0)
        
        # 显示说话状态变化
        if is_speaking != last_is_speaking:
            if is_speaking:
                print(f"🎤 开始说话... (能量: {energy:.4f})")
            else:
                print(f"🔇 停止说话... (能量: {energy:.4f})")
            last_is_speaking = is_speaking
        
        # 更新句子分析器
        current_time = time.time()
        facial_metrics = {'action_units': {}}  # 简化的面部指标
        sentence_analyzer.update(audio_metrics, facial_metrics, current_time)
        
        # 检查是否有新句子
        current_sentence_count = len(sentence_analyzer.sentences)
        if current_sentence_count > last_sentence_count:
            # 有新句子！
            new_sentences = list(sentence_analyzer.sentences)[last_sentence_count:]
            for sentence in new_sentences:
                print("\n" + "=" * 70)
                print(f"✅ 检测到新句子 #{current_sentence_count}")
                print("=" * 70)
                print(f"时间: {sentence.get('start_time_str', '')} - {sentence.get('end_time_str', '')}")
                print(f"时长: {sentence.get('duration', 0):.1f} 秒")
                print(f"情绪: {sentence.get('emotion', '未知')}")
                print(f"内容: \"{sentence.get('content', '')}\"")
                print("=" * 70 + "\n")
            
            last_sentence_count = current_sentence_count
        
        # 每100帧显示一次状态
        frame_count += 1
        if frame_count % 100 == 0:
            print(f"[状态] 已运行 {frame_count} 帧，检测到 {current_sentence_count} 句话")
        
        time.sleep(0.03)  # 30FPS

except KeyboardInterrupt:
    print("\n\n" + "=" * 70)
    print("停止监听")
    print("=" * 70)
    print(f"\n总共检测到 {len(sentence_analyzer.sentences)} 句话：\n")
    
    for i, sentence in enumerate(sentence_analyzer.sentences, 1):
        print(f"{i}. [{sentence.get('start_time_str', '')}] ({sentence.get('duration', 0):.1f}秒) {sentence.get('emotion', '')}")
        print(f"   \"{sentence.get('content', '')}\"")
        print()
    
    if len(sentence_analyzer.sentences) == 0:
        print("❌ 没有检测到任何句子")
        print("\n可能的原因：")
        print("1. 麦克风没有输入")
        print("2. 麦克风音量太小")
        print("3. 没有说话")
        print("4. 能量阈值太高")
        print("\n建议：")
        print("- 检查系统设置中的麦克风")
        print("- 提高麦克风音量")
        print("- 说话时声音要大一些")
        print("- 查看上面的 🎤 开始说话 提示")
        print("  如果没有这个提示，说明没有检测到语音活动")
    else:
        print("✅ 句子检测功能正常工作！")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()
