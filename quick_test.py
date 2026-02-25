"""
快速测试 - 验证系统能否正常启动
"""

def test_imports():
    """测试所有导入"""
    print("测试导入...")
    try:
        import config
        print("  [OK] config")
        
        from video_processor import VideoProcessor
        print("  [OK] VideoProcessor")
        
        from realtime_alert_system import RealtimeAlertSystem
        print("  [OK] RealtimeAlertSystem")
        
        from sentence_analyzer import SentenceAnalyzer
        print("  [OK] SentenceAnalyzer")
        
        # 测试GUI导入（不启动）
        import gui
        print("  [OK] gui")
        
        # 检查LieDetectionGUI类是否有on_alert方法
        if hasattr(gui.LieDetectionGUI, 'on_alert'):
            print("  [OK] LieDetectionGUI.on_alert 方法存在")
        else:
            print("  [ERROR] LieDetectionGUI.on_alert 方法不存在")
            return False
        
        print("\n所有导入测试通过!")
        return True
        
    except Exception as e:
        print(f"\n[ERROR] 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_alert_system():
    """测试提醒系统"""
    print("\n测试提醒系统...")
    try:
        from realtime_alert_system import RealtimeAlertSystem
        
        alert_system = RealtimeAlertSystem()
        print("  [OK] 提醒系统创建成功")
        
        # 测试检查功能
        test_metrics = {
            'eye': {'blink_rate': 35},
            'audio': {'pitch': {'pitch_change': 60}},
            'facial': {'action_units': {}},
            'body': {'abnormality_score': 0.5}
        }
        
        alert_system.check_and_alert(test_metrics)
        print("  [OK] 提醒检查功能正常")
        
        history = alert_system.get_alert_history()
        print(f"  [OK] 检测到 {len(history)} 个提醒")
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] 提醒系统测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_sentence_analyzer():
    """测试逐句分析"""
    print("\n测试逐句分析...")
    try:
        from sentence_analyzer import SentenceAnalyzer
        import time
        
        analyzer = SentenceAnalyzer()
        print("  [OK] 逐句分析器创建成功")
        
        # 简单测试
        current_time = time.time()
        audio_metrics = {'is_speaking': False, 'energy': 0.01, 'pitch': {'current_pitch': 0}}
        facial_metrics = {'action_units': {}}
        
        analyzer.update(audio_metrics, facial_metrics, current_time)
        print("  [OK] 更新功能正常")
        
        stats = analyzer.get_emotion_statistics()
        print(f"  [OK] 情绪统计功能正常")
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] 逐句分析测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("="*60)
    print("快速测试 - 验证系统能否正常启动")
    print("="*60)
    
    results = []
    results.append(test_imports())
    results.append(test_alert_system())
    results.append(test_sentence_analyzer())
    
    print("\n" + "="*60)
    if all(results):
        print("✓ 所有测试通过！系统可以正常启动！")
        print("\n启动命令: python main.py")
        print("="*60)
    else:
        print("✗ 部分测试失败，请检查错误信息")
        print("="*60)
