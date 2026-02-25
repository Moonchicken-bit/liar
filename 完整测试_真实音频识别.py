#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
完整测试：使用真实音频文件测试语音识别
"""

import os
import time

print("=" * 70)
print("完整测试：真实音频识别")
print("=" * 70)

# 检查是否有测试音频文件
test_files = ['test_segment.wav', 'test_simple.wav', 'test_diagnose.wav']
test_file = None

for f in test_files:
    if os.path.exists(f):
        test_file = f
        break

if not test_file:
    print("\n⚠ 没有找到测试音频文件")
    print("   请先运行系统并说话，或者创建一个测试音频文件")
    print("\n创建测试音频的方法：")
    print("   1. 运行 run.bat")
    print("   2. 点击【开始分析】")
    print("   3. 说话几秒钟")
    print("   4. 点击【停止分析】")
    print("   5. 查看 audio_segments/ 目录")
    
    # 检查audio_segments目录
    if os.path.exists('audio_segments'):
        files = [f for f in os.listdir('audio_segments') if f.endswith('.wav')]
        if files:
            test_file = os.path.join('audio_segments', files[0])
            print(f"\n✅ 找到音频片段: {test_file}")
        else:
            print("\n❌ audio_segments/ 目录是空的")
            exit(1)
    else:
        print("\n❌ audio_segments/ 目录不存在")
        exit(1)

print(f"\n使用测试文件: {test_file}")
print(f"文件大小: {os.path.getsize(test_file)} 字节")

# 测试1：直接测试语音识别器
print("\n[测试1] 直接测试语音识别器...")
print("-" * 70)

from speech_recognizer_simple import SpeechRecognizer

recognizer = SpeechRecognizer()

if not recognizer.is_initialized:
    print("❌ 语音识别器初始化失败")
    exit(1)

print(f"✅ 语音识别器初始化成功")
print(f"   引擎: {'Vosk' if recognizer.use_vosk else 'PaddleSpeech' if recognizer.use_paddle else 'Google'}")

# 直接识别测试文件
print(f"\n正在识别: {test_file}")
start_time = time.time()
result = recognizer.recognize_audio_file(test_file)
elapsed = time.time() - start_time

print(f"\n识别结果:")
print(f"  耗时: {elapsed:.2f} 秒")
print(f"  结果: \"{result}\"")

if result is None:
    print(f"\n❌ 识别失败，返回 None")
elif result == '':
    print(f"\n⚠ 识别结果为空字符串")
    print(f"   可能是音频中没有语音，或者音频质量太差")
elif result.startswith('['):
    print(f"\n❌ 返回的是错误标记: {result}")
else:
    print(f"\n✅ 成功识别出文字内容！")

# 测试2：通过句子分析器测试
print("\n[测试2] 通过句子分析器测试...")
print("-" * 70)

from sentence_analyzer import SentenceAnalyzer
from audio_recorder_simple import AudioRecorder

recorder = AudioRecorder()
analyzer = SentenceAnalyzer(
    audio_recorder=recorder,
    speech_recognizer=recognizer
)

print(f"✅ 句子分析器初始化成功")
print(f"   use_real_recognition: {analyzer.use_real_recognition}")

# 直接调用_recognize_speech方法
print(f"\n直接调用 _recognize_speech 方法...")
start_time = time.time()
content = analyzer._recognize_speech(0, 5)  # 假设0-5秒
elapsed = time.time() - start_time

print(f"\n识别结果:")
print(f"  耗时: {elapsed:.2f} 秒")
print(f"  结果: \"{content}\"")

if content.startswith('[语句'):
    print(f"\n❌ 返回的是占位符！")
    print(f"   这说明 use_real_recognition = False")
    print(f"   或者初始化有问题")
elif content.startswith('['):
    print(f"\n⚠ 返回的是错误标记: {content}")
    print(f"   可能是音频提取失败")
else:
    print(f"\n✅ 返回的是真实识别结果！")

print("\n" + "=" * 70)
print("测试完成")
print("=" * 70)

print(f"""
总结：

测试文件: {test_file}

语音识别器测试:
  结果: "{result}"
  
句子分析器测试:
  结果: "{content}"

如果两个测试都返回真实文字（不是占位符或错误标记），
说明语音识别功能正常工作。

如果返回占位符 "[语句 X]"，说明：
  - use_real_recognition = False
  - 需要检查 GUI 初始化

如果返回错误标记 "[无法提取音频]" 等，说明：
  - 音频提取有问题
  - 需要检查音频录制器

如果返回空字符串或 None，说明：
  - 音频中可能没有语音
  - 或者音频质量太差
  - 或者识别引擎有问题
""")
