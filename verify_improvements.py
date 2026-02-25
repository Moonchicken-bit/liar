# -*- coding: utf-8 -*-
"""
验证所有改进是否正确应用
"""

def verify():
    print("="*60)
    print("验证系统改进")
    print("="*60)
    
    passed = 0
    total = 0
    
    # 1. 检查config.py
    total += 1
    try:
        import config
        if config.CAMERA_TYPE == 'default':
            print("[OK] 摄像头类型已设置为default")
            passed += 1
        else:
            print("[WARN] 摄像头类型为:", config.CAMERA_TYPE)
    except Exception as e:
        print("[ERROR] 检查config失败:", e)
    
    # 2. 检查GUI导入
    total += 1
    try:
        with open('gui.py', 'r', encoding='utf-8') as f:
            content = f.read()
        if 'from realtime_alert_system import RealtimeAlertSystem' in content:
            print("[OK] 实时提醒系统已导入")
            passed += 1
        else:
            print("[ERROR] 实时提醒系统未导入")
    except Exception as e:
        print("[ERROR] 检查GUI导入失败:", e)
    
    # 3. 检查GUI初始化
    total += 1
    try:
        with open('gui.py', 'r', encoding='utf-8') as f:
            content = f.read()
        if 'self.alert_system = RealtimeAlertSystem()' in content:
            print("[OK] 实时提醒系统已初始化")
            passed += 1
        else:
            print("[ERROR] 实时提醒系统未初始化")
    except Exception as e:
        print("[ERROR] 检查GUI初始化失败:", e)
    
    # 4. 检查功能调用
    total += 1
    try:
        with open('gui.py', 'r', encoding='utf-8') as f:
            content = f.read()
        if 'self.alert_system.check_and_alert' in content:
            print("[OK] 实时提醒检查已添加")
            passed += 1
        else:
            print("[ERROR] 实时提醒检查未添加")
    except Exception as e:
        print("[ERROR] 检查功能调用失败:", e)
    
    # 5. 检查新文件
    total += 1
    try:
        import os
        files = [
            'realtime_alert_system.py',
            'sentence_analyzer.py',
            'enhanced_report_generator.py'
        ]
        all_exist = all(os.path.exists(f) for f in files)
        if all_exist:
            print("[OK] 所有新文件已创建")
            passed += 1
        else:
            print("[ERROR] 部分新文件缺失")
    except Exception as e:
        print("[ERROR] 检查新文件失败:", e)
    
    # 6. 检查标题
    total += 1
    try:
        with open('gui.py', 'r', encoding='utf-8') as f:
            content = f.read()
        if 'AI心鉴多模态情感分析研判系统' in content:
            print("[OK] 系统标题已更新")
            passed += 1
        else:
            print("[ERROR] 系统标题未更新")
    except Exception as e:
        print("[ERROR] 检查标题失败:", e)
    
    print("="*60)
    print(f"验证结果: {passed}/{total} 项通过")
    print("="*60)
    
    if passed == total:
        print("\n所有改进已正确应用!")
        print("可以运行: python main.py")
        return True
    else:
        print(f"\n有 {total - passed} 项未通过，请检查")
        return False

if __name__ == '__main__':
    verify()
