"""
诊断语音识别问题
"""

print("=" * 60)
print("语音识别问题诊断")
print("=" * 60)

# 1. 检查录音器
print("\n[1] 检查录音器...")
try:
    from audio_recorder_simple import AudioRecorder
    recorder = AudioRecorder()
    print(f"  ✅ 录音器初始化成功")
    print(f"  引擎: {recorder.audio_engine}")
    
    # 测试录音
    print("  测试录音3秒...")
    import time
    recorder.start_recording()
    time.sleep(3)
    recorder.stop_recording()
    
    # 测试提取
    success = recorder.extract_audio_segment(0.5, 2.5, 'test_diagnose.wav')
    if success:
        print(f"  ✅ 音频提取成功: test_diagnose.wav")
        import os
        if os.path.exists('test_diagnose.wav'):
            size = os.path.getsize('test_diagnose.wav')
            print(f"  文件大小: {size} 字节")
    else:
        print(f"  ❌ 音频提取失败")
        
except Exception as e:
    print(f"  ❌ 录音器错误: {e}")
    import traceback
    traceback.print_exc()

# 2. 检查识别器
print("\n[2] 检查识别器...")
try:
    from speech_recognizer_simple import SpeechRecognizer
    recognizer = SpeechRecognizer()
    print(f"  ✅ 识别器初始化成功")
    print(f"  已初始化: {recognizer.is_initialized}")
    print(f"  使用PaddleSpeech: {recognizer.use_paddle}")
    
    # 测试识别
    import os
    if os.path.exists('test_diagnose.wav'):
        print("  测试识别 test_diagnose.wav...")
        print("  注意：如果使用Google识别，需要网络连接，可能需要10-30秒")
        
        import time
        start = time.time()
        result = recognizer.recognize_audio_file('test_diagnose.wav')
        elapsed = time.time() - start
        
        if result:
            print(f"  ✅ 识别成功 (耗时{elapsed:.1f}秒): \"{result}\"")
        else:
            print(f"  ❌ 识别失败 (耗时{elapsed:.1f}秒)")
            print(f"  可能原因：")
            print(f"    - 网络连接问题（如果使用Google识别）")
            print(f"    - 音频太短或无声音")
            print(f"    - 音频质量太差")
    else:
        print("  ⚠️ 测试音频文件不存在，跳过识别测试")
        
except Exception as e:
    print(f"  ❌ 识别器错误: {e}")
    import traceback
    traceback.print_exc()

# 3. 检查句子分析器
print("\n[3] 检查句子分析器...")
try:
    from sentence_analyzer import SentenceAnalyzer
    analyzer = SentenceAnalyzer(
        audio_recorder=recorder if 'recorder' in locals() else None,
        speech_recognizer=recognizer if 'recognizer' in locals() else None
    )
    print(f"  ✅ 句子分析器初始化成功")
    print(f"  使用真实识别: {analyzer.use_real_recognition}")
    
except Exception as e:
    print(f"  ❌ 句子分析器错误: {e}")
    import traceback
    traceback.print_exc()

# 4. 检查网络连接
print("\n[4] 检查网络连接...")
try:
    import urllib.request
    urllib.request.urlopen('https://www.google.com', timeout=5)
    print(f"  ✅ 网络连接正常")
except Exception as e:
    print(f"  ❌ 网络连接失败: {e}")
    print(f"  提示：Google语音识别需要网络连接")

# 5. 检查audio_segments目录
print("\n[5] 检查音频文件...")
import os
if os.path.exists('audio_segments'):
    files = os.listdir('audio_segments')
    if files:
        print(f"  找到 {len(files)} 个音频文件:")
        for f in files[:5]:  # 只显示前5个
            path = os.path.join('audio_segments', f)
            size = os.path.getsize(path)
            print(f"    - {f} ({size} 字节)")
    else:
        print(f"  ⚠️ audio_segments目录为空")
else:
    print(f"  ⚠️ audio_segments目录不存在")

print("\n" + "=" * 60)
print("诊断完成")
print("=" * 60)

print("\n建议：")
print("1. 如果录音器失败 -> 检查麦克风连接")
print("2. 如果识别器失败 -> 检查网络连接")
print("3. 如果音频文件为空 -> 说话时间太短或麦克风无声音")
print("4. 如果识别超时 -> 网络太慢，考虑安装PaddleSpeech离线识别")
