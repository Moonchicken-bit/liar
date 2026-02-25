#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试麦克风输入
显示实时能量值，帮助调试麦克风问题
"""

import time
from audio_analyzer import AudioAnalyzer

print("=" * 70)
print("测试麦克风输入")
print("=" * 70)

print("\n正在初始化音频分析器...")
try:
    audio_analyzer = AudioAnalyzer()
    
    # 初始化音频输入（关键！）
    if not audio_analyzer.initialize_audio():
        print("❌ 音频初始化失败")
        print("   请检查麦克风设置")
        input("\n按任意键退出...")
        exit(1)
    
    print("✅ 初始化成功")
    print("   音频流已启动")
    
except Exception as e:
    print(f"❌ 初始化失败: {e}")
    import traceback
    traceback.print_exc()
    input("\n按任意键退出...")
    exit(1)

print("\n" + "=" * 70)
print("开始监听麦克风...")
print("请对着麦克风大声说话！")
print("观察能量值的变化")
print("=" * 70)
print("\n能量阈值: 0.005 (能量超过这个值才会检测为说话)")
print("按 Ctrl+C 停止\n")

max_energy = 0
speaking_count = 0
total_count = 0

try:
    while True:
        # 分析音频
        audio_metrics = audio_analyzer.analyze_audio_chunk()
        
        # 获取能量和说话状态
        energy = audio_metrics.get('energy', 0)
        is_speaking = audio_metrics.get('is_speaking', False)
        
        # 更新统计
        total_count += 1
        if is_speaking:
            speaking_count += 1
        if energy > max_energy:
            max_energy = energy
        
        # 显示能量条
        bar_length = int(energy * 1000)  # 放大1000倍显示
        bar = "█" * min(bar_length, 50)
        
        # 显示状态
        status = "🎤 说话中" if is_speaking else "🔇 静音  "
        
        print(f"\r{status} | 能量: {energy:.6f} | {bar}                    ", end='', flush=True)
        
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\n\n" + "=" * 70)
    print("测试结束")
    print("=" * 70)
    print(f"\n统计信息：")
    print(f"  总帧数: {total_count}")
    print(f"  检测到说话: {speaking_count} 帧 ({speaking_count/total_count*100:.1f}%)")
    print(f"  最大能量: {max_energy:.6f}")
    print(f"  能量阈值: 0.005000")
    
    print(f"\n分析：")
    if max_energy < 0.001:
        print("❌ 能量极低（< 0.001）")
        print("   麦克风可能没有输入，或者被静音了")
        print("\n解决方法：")
        print("  1. 检查麦克风是否插好")
        print("  2. 检查麦克风是否被静音")
        print("  3. 在 Windows 设置中测试麦克风")
        print("  4. 右键点击音量图标 → 声音设置 → 输入设备")
        print("  5. 确保选择了正确的麦克风")
        print("  6. 调高麦克风音量")
    
    elif max_energy < 0.005:
        print("⚠ 能量较低（< 0.005）")
        print("   麦克风有输入，但音量太小")
        print("\n解决方法：")
        print("  1. 提高麦克风音量")
        print("  2. 说话时声音要大")
        print("  3. 距离麦克风近一些（10-20厘米）")
        print("  4. 在 Windows 设置中调高麦克风音量")
    
    elif speaking_count == 0:
        print("⚠ 能量足够，但没有检测到说话")
        print("   可能是在测试时没有说话")
        print("\n建议：")
        print("  重新运行测试，并持续说话")
    
    else:
        print("✅ 麦克风工作正常！")
        print(f"   检测到说话 {speaking_count} 次")
        print(f"   最大能量 {max_energy:.6f} (超过阈值)")
        print("\n现在可以运行完整系统了：")
        print("  1. 双击 run.bat")
        print("  2. 点击【开始分析】")
        print("  3. 说话")
        print("  4. 查看【语句】选项卡")

except Exception as e:
    print(f"\n❌ 错误: {e}")
    import traceback
    traceback.print_exc()

print("\n按任意键退出...")
input()
