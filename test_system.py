"""
快速测试系统集成
"""

print("=" * 60)
print("系统集成测试")
print("=" * 60)

# 测试1：导入模块
print("\n[测试1] 导入模块...")
try:
    from audio_recorder_simple import AudioRecorder
    print("  ✅ audio_recorder_simple 导入成功")
except Exception as e:
    print(f"  ❌ audio_recorder_simple 导入失败: {e}")

try:
    from speech_recognizer_simple import SpeechRecognizer
    print("  ✅ speech_recognizer_simple 导入成功")
except Exception as e:
    print(f"  ❌ speech_recognizer_simple 导入失败: {e}")

try:
    from sentence_analyzer import SentenceAnalyzer
    print("  ✅ sentence_analyzer 导入成功")
except Exception as e:
    print(f"  ❌ sentence_analyzer 导入失败: {e}")

# 测试2：初始化录音器
print("\n[测试2] 初始化录音器...")
try:
    recorder = AudioRecorder()
    print(f"  ✅ 录音器初始化成功")
    print(f"  引擎: {recorder.audio_engine}")
except Exception as e:
    print(f"  ❌ 录音器初始化失败: {e}")

# 测试3：初始化识别器
print("\n[测试3] 初始化识别器...")
try:
    recognizer = SpeechRecognizer()
    print(f"  ✅ 识别器初始化成功")
    if recognizer.is_initialized:
        engine = 'PaddleSpeech (离线)' if recognizer.use_paddle else 'Google (在线)'
        print(f"  引擎: {engine}")
    else:
        print(f"  引擎: 占位符模式")
except Exception as e:
    print(f"  ❌ 识别器初始化失败: {e}")

# 测试4：初始化句子分析器
print("\n[测试4] 初始化句子分析器...")
try:
    analyzer = SentenceAnalyzer(
        audio_recorder=recorder,
        speech_recognizer=recognizer
    )
    print(f"  ✅ 句子分析器初始化成功")
    print(f"  使用真实识别: {analyzer.use_real_recognition}")
except Exception as e:
    print(f"  ❌ 句子分析器初始化失败: {e}")

# 测试5：PDF生成器
print("\n[测试5] 测试PDF生成器...")
try:
    from practical_pdf_generator import PracticalPDFGenerator
    generator = PracticalPDFGenerator()
    print(f"  ✅ PDF生成器初始化成功")
except Exception as e:
    print(f"  ❌ PDF生成器初始化失败: {e}")

print("\n" + "=" * 60)
print("测试完成！")
print("=" * 60)

print("\n系统状态：")
print(f"  录音器: {recorder.audio_engine}")
if recognizer.is_initialized:
    engine = 'PaddleSpeech (离线)' if recognizer.use_paddle else 'Google (在线)'
    print(f"  识别器: {engine}")
else:
    print(f"  识别器: 占位符模式")
print(f"  真实识别: {'是' if analyzer.use_real_recognition else '否'}")

print("\n可以启动GUI了：python gui.py")
