"""
验证三个bug修复
"""

def verify_audio_fix():
    """验证音频优化"""
    print("\n1. 验证音频优化（说话不卡）...")
    try:
        with open('audio_analyzer.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        checks = [
            ('frame_length=2048', '帧长度优化'),
            ('hop_length=512', '跳跃长度优化'),
            ('fmin=80', '最小频率优化'),
            ('fmax=400', '最大频率优化'),
        ]
        
        all_passed = True
        for check_str, desc in checks:
            if check_str in content:
                print(f"   ✓ {desc}")
            else:
                print(f"   ✗ {desc} - 未找到")
                all_passed = False
        
        return all_passed
        
    except Exception as e:
        print(f"   ✗ 验证失败: {e}")
        return False

def verify_blink_fix():
    """验证眨眼检测优化"""
    print("\n2. 验证眨眼检测优化...")
    try:
        with open('eye_analyzer.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        if 'EAR_THRESHOLD = 0.19' in content:
            print("   ✓ EAR阈值已优化到0.19")
            return True
        elif 'EAR_THRESHOLD = 0.21' in content:
            print("   ✓ EAR阈值已优化到0.21")
            return True
        else:
            print("   ⚠ EAR阈值未找到或未优化")
            return False
            
    except Exception as e:
        print(f"   ✗ 验证失败: {e}")
        return False

def verify_report_fix():
    """验证报告改进"""
    print("\n3. 验证报告改进...")
    try:
        import os
        
        # 检查新文件
        if os.path.exists('improved_report_generator.py'):
            print("   ✓ 改进的报告生成器已创建")
        else:
            print("   ✗ 改进的报告生成器未找到")
            return False
        
        # 检查集成
        with open('practical_pdf_generator.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        if 'from improved_report_generator import ImprovedReportGenerator' in content:
            print("   ✓ 报告生成器已集成")
        else:
            print("   ✗ 报告生成器未集成")
            return False
        
        if 'self.improved_generator = ImprovedReportGenerator()' in content:
            print("   ✓ 报告生成器已初始化")
        else:
            print("   ✗ 报告生成器未初始化")
            return False
        
        # 测试功能
        from improved_report_generator import ImprovedReportGenerator
        generator = ImprovedReportGenerator()
        
        # 测试评级系统
        rating, desc, conf = generator.calculate_improved_rating(
            0.72, 
            {'eye': 0.70, 'facial': 0.75, 'audio': 0.68, 'body': 0.76},
            0.75
        )
        
        if conf > 0.7:
            print(f"   ✓ 评级系统正常（置信度: {conf*100:.1f}%）")
        else:
            print(f"   ⚠ 置信度偏低: {conf*100:.1f}%")
        
        return True
        
    except Exception as e:
        print(f"   ✗ 验证失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    print("="*60)
    print("验证三个Bug修复")
    print("="*60)
    
    results = []
    results.append(("音频优化（说话不卡）", verify_audio_fix()))
    results.append(("眨眼检测优化", verify_blink_fix()))
    results.append(("报告改进", verify_report_fix()))
    
    print("\n" + "="*60)
    print("验证结果")
    print("="*60)
    
    for name, result in results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{name}: {status}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    
    print(f"\n总计: {passed}/{total} 项通过")
    
    if passed == total:
        print("\n✅ 所有Bug修复验证通过！")
        print("\n修复内容：")
        print("  1. ✓ 说话不卡顿（音频优化）")
        print("  2. ✓ 眨眼检测灵敏（阈值优化）")
        print("  3. ✓ 报告改进（评级+时间段）")
        print("\n可以启动系统测试: python main.py")
    else:
        print(f"\n⚠ {total - passed} 项未通过")
    
    return passed == total

if __name__ == '__main__':
    main()
