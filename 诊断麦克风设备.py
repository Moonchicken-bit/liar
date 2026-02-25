#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
诊断麦克风设备
列出所有可用的音频输入设备，并测试默认设备
"""

import pyaudio
import numpy as np
import time

print("=" * 70)
print("麦克风设备诊断工具")
print("=" * 70)

# 初始化PyAudio
p = pyaudio.PyAudio()

print("\n可用的音频输入设备：\n")
print(f"{'索引':<6} {'名称':<50} {'输入通道':<10}")
print("-" * 70)

# 列出所有设备
default_input_index = None
try:
    default_input_index = p.get_default_input_device_info()['index']
except:
    pass

input_devices = []
for i in range(p.get_device_count()):
    try:
        info = p.get_device_info_by_index(i)
        if info['maxInputChannels'] > 0:  # 只显示输入设备
            is_default = " [默认]" if i == default_input_index else ""
            print(f"{i:<6} {info['name']:<50} {info['maxInputChannels']:<10}{is_default}")
            input_devices.append((i, info))
    except Exception as e:
        pass

if len(input_devices) == 0:
    print("\n❌ 没有找到任何音频输入设备！")
    print("   请检查麦克风是否连接")
    p.terminate()
    input("\n按任意键退出...")
    exit(1)

print("\n" + "=" * 70)
print("测试默认输入设备")
print("=" * 70)

if default_input_index is None:
    print("\n❌ 无法获取默认输入设备")
    print("   尝试使用第一个可用设备...")
    default_input_index = input_devices[0][0]

default_info = p.get_device_info_by_index(default_input_index)
print(f"\n设备索引: {default_input_index}")
print(f"设备名称: {default_info['name']}")
print(f"输入通道: {default_info['maxInputChannels']}")
print(f"采样率: {int(default_info['defaultSampleRate'])} Hz")

print("\n正在测试音频输入...")
print("请对着麦克风说话！\n")

# 测试音频输入
try:
    stream = p.open(
        format=pyaudio.paFloat32,
        channels=1,
        rate=16000,
        input=True,
        input_device_index=default_input_index,
        frames_per_buffer=1024
    )
    
    print("✅ 音频流已打开")
    print("正在监听 5 秒...\n")
    
    max_energy = 0
    frame_count = 0
    speaking_frames = 0
    
    start_time = time.time()
    while time.time() - start_time < 5:
        try:
            # 读取音频数据
            data = stream.read(1024, exception_on_overflow=False)
            audio_data = np.frombuffer(data, dtype=np.float32)
            
            # 计算能量
            energy = np.sqrt(np.mean(audio_data ** 2))
            
            if energy > max_energy:
                max_energy = energy
            
            if energy > 0.005:
                speaking_frames += 1
            
            # 显示能量条
            bar_length = int(energy * 1000)
            bar = "█" * min(bar_length, 50)
            status = "🎤 说话" if energy > 0.005 else "🔇 静音"
            
            print(f"\r{status} | 能量: {energy:.6f} | {bar}                    ", end='', flush=True)
            
            frame_count += 1
            time.sleep(0.03)
            
        except Exception as e:
            print(f"\n读取音频数据时出错: {e}")
            break
    
    stream.stop_stream()
    stream.close()
    
    print("\n\n" + "=" * 70)
    print("测试结果")
    print("=" * 70)
    print(f"\n总帧数: {frame_count}")
    print(f"检测到说话: {speaking_frames} 帧 ({speaking_frames/frame_count*100:.1f}%)")
    print(f"最大能量: {max_energy:.6f}")
    print(f"能量阈值: 0.005000")
    
    if max_energy < 0.001:
        print("\n❌ 能量极低（< 0.001）")
        print("   麦克风可能没有输入，或者被静音了")
        print("\n可能的原因：")
        print("  1. 麦克风被静音")
        print("  2. 选择了错误的输入设备")
        print("  3. 麦克风权限被禁用")
        print("  4. 驱动程序问题")
        print("\n解决方法：")
        print("  1. 右键点击音量图标 → 声音设置")
        print("  2. 选择正确的输入设备")
        print("  3. 测试麦克风")
        print("  4. 调高麦克风音量")
        print("  5. 检查应用权限（设置 → 隐私 → 麦克风）")
    elif max_energy < 0.005:
        print("\n⚠ 能量较低（< 0.005）")
        print("   麦克风有输入，但音量太小")
        print("\n解决方法：")
        print("  1. 提高麦克风音量")
        print("  2. 说话时声音要大")
        print("  3. 距离麦克风近一些")
    else:
        print("\n✅ 麦克风工作正常！")
        print(f"   最大能量 {max_energy:.6f} (超过阈值)")
        print("\n系统应该可以正常工作了")
    
except Exception as e:
    print(f"\n❌ 打开音频流失败: {e}")
    print("\n可能的原因：")
    print("  1. 设备正在被其他程序使用")
    print("  2. 驱动程序问题")
    print("  3. 权限问题")
    import traceback
    traceback.print_exc()

p.terminate()

print("\n按任意键退出...")
input()
