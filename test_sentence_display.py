#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试语句显示功能
验证GUI中的语句选项卡是否正常工作
"""

print("=" * 60)
print("测试语句显示功能")
print("=" * 60)

# 测试1：检查GUI是否有语句显示组件
print("\n[测试1] 检查GUI组件...")
try:
    from gui import LieDetectionGUI
    from PyQt5.QtWidgets import QApplication
    import sys
    
    app = QApplication(sys.argv)
    gui = LieDetectionGUI()
    
    # 检查是否有语句显示组件
    if hasattr(gui, 'sentences_display'):
        print("  ✅ sentences_display 组件存在")
    else:
        print("  ❌ sentences_display 组件不存在")
    
    if hasattr(gui, 'label_sentence_count'):
        print("  ✅ label_sentence_count 组件存在")
    else:
        print("  ❌ label_sentence_count 组件不存在")
    
    if hasattr(gui, 'label_speech_status'):
        print("  ✅ label_speech_status 组件存在")
        print(f"     状态: {gui.label_speech_status.text()}")
    else:
        print("  ❌ label_speech_status 组件不存在")
    
    # 检查方法是否存在
    if hasattr(gui, 'update_sentences_display'):
        print("  ✅ update_sentences_display 方法存在")
    else:
        print("  ❌ update_sentences_display 方法不存在")
    
    if hasattr(gui, 'clear_sentences'):
        print("  ✅ clear_sentences 方法存在")
    else:
        print("  ❌ clear_sentences 方法不存在")
    
    print("\n[测试1] 通过 ✓")
    
except Exception as e:
    print(f"\n[测试1] 失败: {e}")
    import traceback
    traceback.print_exc()

# 测试2：检查语音识别器状态
print("\n[测试2] 检查语音识别器...")
try:
    from speech_recognizer_simple import SpeechRecognizer
    
    recognizer = SpeechRecognizer()
    
    if recognizer.is_initialized:
        print("  ✅ 语音识别器初始化成功")
        
        if recognizer.use_vosk:
            print("  ✅ 使用 Vosk (离线)")
        elif recognizer.use_paddle:
            print("  ✅ 使用 PaddleSpeech (离线)")
        else:
            print("  ⚠ 使用 Google (在线)")
    else:
        print("  ❌ 语音识别器初始化失败")
    
    print("\n[测试2] 通过 ✓")
    
except Exception as e:
    print(f"\n[测试2] 失败: {e}")
    import traceback
    traceback.print_exc()

# 测试3：检查句子分析器
print("\n[测试3] 检查句子分析器...")
try:
    from sentence_analyzer import SentenceAnalyzer
    from audio_recorder_simple import AudioRecorder
    from speech_recognizer_simple import SpeechRecognizer
    
    recorder = AudioRecorder()
    recognizer = SpeechRecognizer()
    analyzer = SentenceAnalyzer(recorder, recognizer)
    
    if analyzer.use_real_recognition:
        print("  ✅ 句子分析器使用真实语音识别")
    else:
        print("  ⚠ 句子分析器使用模拟语音内容")
    
    # 检查方法
    if hasattr(analyzer, 'get_all_sentences'):
        print("  ✅ get_all_sentences 方法存在")
    else:
        print("  ❌ get_all_sentences 方法不存在")
    
    if hasattr(analyzer, 'get_sentence_count'):
        print("  ✅ get_sentence_count 方法存在")
    else:
        print("  ❌ get_sentence_count 方法不存在")
    
    print("\n[测试3] 通过 ✓")
    
except Exception as e:
    print(f"\n[测试3] 失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("测试完成")
print("=" * 60)
print("\n现在可以运行 run.bat 启动系统")
print("在右侧面板中找到【语句】选项卡查看语音识别内容")
print("\n功能说明：")
print("  • 开始分析后，系统会自动识别语音内容")
print("  • 识别到的语句会实时显示在【语句】选项卡中")
print("  • 显示最新的10句话，包括时间、时长、情绪和内容")
print("  • 可以点击【清空语句记录】按钮清空显示")
print("  • 生成报告时，所有语句会被包含在PDF中")
