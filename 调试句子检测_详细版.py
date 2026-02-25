#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
调试句子检测 - 详细版
显示每一帧的状态，帮助诊断为什么句子无法被检测
"""

import time
from audio_analyzer import AudioAnalyzer
from sentence_analyzer import SentenceAnalyzer
from audio_recorder_simple import AudioRecorder
from speech_recognizer_simple import SpeechRecognizer

print("=" * 70)
print("句子检测调试工具 - 详细版")
print("=" * 70)

# 初始化组件
print("\n正在初始化...")
try:
    audio_analyzer = AudioAnalyzer()
    
    # 初始化音频输入
    if not audio_analyzer.initialize_audio():
        print("❌ 音频初始化失败")
        input("\n按任意键退出...")
        exit(1)
    
    recorder = AudioRecorder()
    recognizer = SpeechRecognizer()
    sentence_analyzer = SentenceAnalyzer(recorder, recognizer)
    
    print("✅ 初始化成功")
    print(f"   语音识别: {'Vosk (离线)' if recognizer.use_vosk else 'Google (在线)'}")
    print(f"   静默阈值: {sentence_analyzer.silence_threshold} 秒")
    
except Exception as e:
    print(f"❌ 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    input("\n按任意键退出...")
    exit(1)

print("\n" + "=" * 70)
print("开始监听 10 秒...")
print("请对着麦克风说话，每句话之间停顿 1 秒以上！")
print("=" * 70 + "\n")

frame_count = 0
last_is_speaking = False
last_sentence_count = 0
start_time = time.time()

# 状态跟踪
speaking_start_time = None
silence_start_time = None

try:
    while time.time() - start_time < 10:  # 运行10秒
        # 分析音频
        audio_metrics = audio_analyzer.analyze_audio_chunk()
        
        # 获取关键信息
        is_speaking = audio_metrics.get('is_speaking', False)
        energy = audio_metrics.get('energy', 0)
        
        # 检测状态变化
        if is_speaking != last_is_speaking:
            if is_speaking:
                speaking_start_time = time.time()
                silence_duration = time.time() - silence_start_time if silence_start_time else 0
                print(f"\n🎤 开始说话 (能量: {energy:.4f}, 静默了 {silence_duration:.2f}秒)")
            else:
                silence_start_time = time.time()
                speaking_duration = time.time() - speaking_start_time if speaking_start_time else 0
                print(f"\n🔇 停止说话 (能量: {energy:.4f}, 说了 {speaking_duration:.2f}秒)")
            last_is_speaking = is_speaking
        
        # 更新句子分析器
        current_time = time.time()
        facial_metrics = {'action_units': {}}  # 简化的面部指标
        
        # 显示句子分析器的内部状态
        before_update = {
            'is_speaking': sentence_analyzer.is_speaking,
            'current_sentence': sentence_analyzer.current_sentence is not None,
            'last_speech_time': sentence_analyzer.last_speech_time
        }
        
        sentence_analyzer.update(audio_metrics, facial_metrics, current_time)
        
        after_update = {
            'is_speaking': sentence_analyzer.is_speaking,
            'current_sentence': sentence_analyzer.current_sentence is not None,
            'last_speech_time': sentence_analyzer.last_speech_time
        }
        
        # 检测状态变化
        if before_update['current_sentence'] != after_update['current_sentence']:
            if after_update['current_sentence']:
                print(f"   ✓ 句子分析器：开始新句子")
            else:
                print(f"   ✓ 句子分析器：结束句子")
        
        # 检查是否有新句子
        current_sentence_count = len(sentence_analyzer.sentences)
        if current_sentence_count > last_sentence_count:
            # 有新句子！
            new_sentence = list(sentence_analyzer.sentences)[-1]
            print("\n" + "=" * 70)
            print(f"✅ 检测到新句子 #{current_sentence_count}")
            print("=" * 70)
            print(f"时间: {new_sentence.get('start_time_str', '')} - {new_sentence.get('end_time_str', '')}")
            print(f"时长: {new_sentence.get('duration', 0):.1f} 秒")
            print(f"情绪: {new_sentence.get('emotion', '未知')}")
            print(f"内容: \"{new_sentence.get('content', '')}\"")
            print("=" * 70 + "\n")
            
            last_sentence_count = current_sentence_count
        
        # 显示当前状态（每秒一次）
        if frame_count % 30 == 0:
            elapsed = time.time() - start_time
            status = "🎤 说话中" if is_speaking else "🔇 静音  "
            
            # 计算静默时长
            silence_duration = 0
            if not is_speaking and sentence_analyzer.last_speech_time:
                silence_duration = current_time - sentence_analyzer.last_speech_time
            
            print(f"[{elapsed:.1f}s] {status} | 能量: {energy:.4f} | "
                  f"句子: {current_sentence_count} | "
                  f"当前句子: {'是' if sentence_analyzer.current_sentence else '否'} | "
                  f"静默: {silence_duration:.2f}s")
        
        time.sleep(0.03)  # 30FPS
        frame_count += 1

except KeyboardInterrupt:
    print("\n\n用户中断")
except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 70)
print("测试结束")
print("=" * 70)
print(f"\n总共检测到 {len(sentence_analyzer.sentences)} 句话\n")

if len(sentence_analyzer.sentences) > 0:
    print("检测到的句子：\n")
    for i, sentence in enumerate(sentence_analyzer.sentences, 1):
        print(f"{i}. [{sentence.get('start_time_str', '')}] ({sentence.get('duration', 0):.1f}秒) {sentence.get('emotion', '')}")
        print(f"   \"{sentence.get('content', '')}\"")
        print()
    print("✅ 句子检测功能正常工作！")
else:
    print("❌ 没有检测到任何句子\n")
    print("可能的原因：")
    print("1. 没有说话")
    print("2. 说话时间太短（< 0.5秒）")
    print("3. 停顿时间不够（需要 > 1秒）")
    print("4. 能量阈值太高")
    print("\n调试信息：")
    print(f"- 静默阈值: {sentence_analyzer.silence_threshold} 秒")
    print(f"- 当前是否在说话: {sentence_analyzer.is_speaking}")
    print(f"- 当前句子: {sentence_analyzer.current_sentence is not None}")
    print(f"- 最后说话时间: {sentence_analyzer.last_speech_time}")
    print("\n建议：")
    print("- 说话时声音要大")
    print("- 每句话之间停顿 1-2 秒")
    print("- 每句话至少说 1 秒钟")

print("\n按任意键退出...")
input()
