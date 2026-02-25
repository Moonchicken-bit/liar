#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
列出所有可用的音频输入设备
帮助选择正确的麦克风
"""

import pyaudio

print("=" * 70)
print("列出所有音频设备")
print("=" * 70)

try:
    p = pyaudio.PyAudio()
    
    print(f"\n找到 {p.get_device_count()} 个音频设备：\n")
    
    default_input = p.get_default_input_device_info()
    default_input_index = default_input['index']
    
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        
        # 只显示输入设备
        if info['maxInputChannels'] > 0:
            is_default = " [默认]" if i == default_input_index else ""
            print(f"设备 {i}{is_default}:")
            print(f"  名称: {info['name']}")
            print(f"  输入声道数: {info['maxInputChannels']}")
            print(f"  采样率: {int(info['defaultSampleRate'])} Hz")
            print()
    
    print("=" * 70)
    print(f"当前默认输入设备: {default_input['name']}")
    print(f"设备索引: {default_input_index}")
    print("=" * 70)
    
    p.terminate()
    
except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()

print("\n按任意键退出...")
input()
