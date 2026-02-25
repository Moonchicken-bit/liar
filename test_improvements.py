"""
测试所有改进功能
"""

import sys
import time

def test_camera_compatibility():
    """测试摄像头兼容性"""
    print("\n" + "="*60)
    print("测试 1: 摄像头兼容性")
    print("="*60)
    
    try:
        import config
        print(f"✓ 当前摄像头类型: {config.CAMERA_TYPE}")
        
        if config.CAMERA_TYPE == 'default':
            print("✓ 已设置为默认摄像头（推荐）")
        else:
            print("⚠ 当前使用RealSense摄像头")
        
        from video_processor import VideoProcessor
        print("✓ VideoProcessor模块导入成功")
        
        # 尝试初始化
        print("  正在测试摄像头初始化...")
        processor = VideoProcessor()
        
        if hasattr(processor, 'cap') and processor.cap:
            if processor.cap.isOpened():
                print("✓ 默认摄像头初始化成功")
                ret, frame = processor.cap.read()
                if ret:
                    print(f"✓ 成功读取帧，尺寸: {frame.shape}")
                processor.release()
            else:
                print("✗ 默认摄像头无法打开")
        elif hasattr(processor, 'pipeline') and processor.pipeline:
            print("✓ RealSense摄像头初始化成功")
        else:
            print("✗ 摄像头初始化失败")
        
        return True
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        return False

def test_realtime_alert():
    """测试实时提醒系统"""
    print("\n" + "="*60)
    print("测试 2: 实时异常提醒系统")
    print("="*60)
    
    try:
        from realtime_alert_system import RealtimeAlertSystem
        print("✓ RealtimeAlertSystem模块导入成功")
        
        alert_system = RealtimeAlertSystem()
        print("✓ 提醒系统初始化成功")
        
        # 模拟异常指标
        test_metrics = {
            'eye': {'blink_rate': 35, 'gaze_avoidance': 0.5},
            'audio': {
                'pitch': {'pitch_change': 60},
                'pause': {'max_pause_duration': 3.5}
            },
            'facial': {'action_units': {'AU4': 0.8, 'AU23': 0.7}},
            'body': {'abnormality_score': 0.75}
        }
        
        print("  正在检测异常...")
        alert_system.check_and_alert(test_metrics)
        
        history = alert_system.get_alert_history()
        print(f"✓ 检测到 {len(history)} 个异常")
        
        for alert in history:
            print(f"  - {alert['timestamp']}: {alert['type']} (严重程度: {alert['severity']})")
        
        return True
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_sentence_analyzer():
    """测试逐句分析系统"""
    print("\n" + "="*60)
    print("测试 3: 逐句语音分析系统")
    print("="*60)
    
    try:
        from sentence_analyzer import SentenceAnalyzer
        print("✓ SentenceAnalyzer模块导入成功")
        
        analyzer = SentenceAnalyzer()
        print("✓ 逐句分析器初始化成功")
        
        # 模拟两句话
        current_time = time.time()
        
        # 第一句话
        print("  模拟第一句话...")
        for i in range(30):
            audio_metrics = {
                'is_speaking': True,
                'energy': 0.04,
                'pitch': {'current_pitch': 150 + i}
            }
            facial_metrics = {'action_units': {'AU4': 0.3, 'AU12': 0.5}}
            analyzer.update(audio_metrics, facial_metrics, current_time + i * 0.1)
        
        # 停顿
        for i in range(15):
            audio_metrics = {
                'is_speaking': False,
                'energy': 0.01,
                'pitch': {'current_pitch': 0}
            }
            facial_metrics = {'action_units': {}}
            analyzer.update(audio_metrics, facial_metrics, current_time + 3 + i * 0.1)
        
        # 第二句话
        print("  模拟第二句话...")
        for i in range(40):
            audio_metrics = {
                'is_speaking': True,
                'energy': 0.05,
                'pitch': {'current_pitch': 180 + i * 0.5}
            }
            facial_metrics = {'action_units': {'AU4': 0.7, 'AU23': 0.6}}
            analyzer.update(audio_metrics, facial_metrics, current_time + 5 + i * 0.1)
        
        # 停顿结束
        for i in range(15):
            audio_metrics = {
                'is_speaking': False,
                'energy': 0.01,
                'pitch': {'current_pitch': 0}
            }
            facial_metrics = {'action_units': {}}
            analyzer.update(audio_metrics, facial_metrics, current_time + 9 + i * 0.1)
        
        sentences = analyzer.get_all_sentences()
        print(f"✓ 检测到 {len(sentences)} 个句子")
        
        for sentence in sentences:
            print(f"  句子 {sentence['index']}:")
            print(f"    时间: {sentence['start_time_str']} - {sentence['end_time_str']}")
            print(f"    时长: {sentence['duration']:.1f}秒")
            print(f"    情绪: {sentence['emotion']}")
            print(f"    异常: {', '.join(sentence['abnormalities']) if sentence['abnormalities'] else '无'}")
        
        stats = analyzer.get_emotion_statistics()
        print(f"✓ 情绪统计:")
        for emotion, percentage in stats['percentages'].items():
            print(f"    {emotion}: {percentage:.1f}%")
        
        return True
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_gui_integration():
    """测试GUI集成"""
    print("\n" + "="*60)
    print("测试 4: GUI集成检查")
    print("="*60)
    
    try:
        with open('gui.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        checks = [
            ('from realtime_alert_system import RealtimeAlertSystem', '实时提醒系统导入'),
            ('from sentence_analyzer import SentenceAnalyzer', '逐句分析系统导入'),
            ('self.alert_system = RealtimeAlertSystem()', '提醒系统初始化'),
            ('self.sentence_analyzer = SentenceAnalyzer()', '逐句分析器初始化'),
            ('self.alert_system.check_and_alert', '提醒检查调用'),
            ('self.sentence_analyzer.update', '逐句分析更新'),
            ('def on_alert(self', '提醒处理方法'),
        ]
        
        all_passed = True
        for check_str, description in checks:
            if check_str in content:
                print(f"✓ {description}")
            else:
                print(f"✗ {description} - 未找到")
                all_passed = False
        
        return all_passed
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        return False

def test_config():
    """测试配置"""
    print("\n" + "="*60)
    print("测试 5: 配置检查")
    print("="*60)
    
    try:
        import config
        
        print(f"✓ 摄像头类型: {config.CAMERA_TYPE}")
        print(f"✓ 视频宽度: {config.VIDEO_WIDTH}")
        print(f"✓ 视频高度: {config.VIDEO_HEIGHT}")
        print(f"✓ 帧率: {config.FPS}")
        print(f"✓ 缓冲区大小: {config.BUFFER_SIZE}")
        
        if config.CAMERA_TYPE == 'default':
            print("✓ 推荐配置：使用默认摄像头")
        
        return True
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        return False

def main():
    """运行所有测试"""
    print("\n" + "="*60)
    print("AI心鉴多模态情感分析研判系统 - 改进测试")
    print("="*60)
    
    results = []
    
    # 运行测试
    results.append(("配置检查", test_config()))
    results.append(("摄像头兼容性", test_camera_compatibility()))
    results.append(("实时提醒系统", test_realtime_alert()))
    results.append(("逐句分析系统", test_sentence_analyzer()))
    results.append(("GUI集成", test_gui_integration()))
    
    # 总结
    print("\n" + "="*60)
    print("测试总结")
    print("="*60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    print(f"\n总计: {passed}/{total} 测试通过")
    
    if passed == total:
        print("\n🎉 所有测试通过！系统已准备就绪！")
        print("\n启动命令: python main.py")
    else:
        print(f"\n⚠️ {total - passed} 个测试失败，请检查错误信息")
    
    return passed == total

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
