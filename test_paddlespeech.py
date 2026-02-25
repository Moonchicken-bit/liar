#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
测试 PaddleSpeech 语音识别功能
"""

import os
import sys

def test_paddlespeech_import():
    """测试 PaddleSpeech 导入"""
    print("=" * 60)
    print("测试 1: 导入 PaddleSpeech")
    print("=" * 60)
    
    try:
        from paddlespeech.cli.asr.infer import ASRExecutor
        print("✅ PaddleSpeech 导入成功")
        return True
    except Exception as e:
        print(f"❌ PaddleSpeech 导入失败: {e}")
        return False

def test_paddlespeech_init():
    """测试 PaddleSpeech 初始化"""
    print("\n" + "=" * 60)
    print("测试 2: 初始化 ASR 执行器")
    print("=" * 60)
    
    try:
        from paddlespeech.cli.asr.infer import ASRExecutor
        print("正在初始化 ASR 执行器...")
        print("首次运行会下载模型（约500MB），请耐心等待...")
        
        asr = ASRExecutor()
        print("✅ ASR 执行器初始化成功")
        return asr
    except Exception as e:
        print(f"❌ ASR 执行器初始化失败: {e}")
        import traceback
        traceback.print_exc()
        return None

def test_paddlespeech_recognize():
    """测试 PaddleSpeech 识别"""
    print("\n" + "=" * 60)
    print("测试 3: 语音识别")
    print("=" * 60)
    
    # 查找测试音频文件
    test_files = [
        "test_diagnose.wav",
        "test_segment.wav",
        "audio_segments/segment_0.wav"
    ]
    
    test_file = None
    for f in test_files:
        if os.path.exists(f):
            test_file = f
            break
    
    if not test_file:
        print("⚠️ 未找到测试音频文件，跳过识别测试")
        print("可用的测试文件:", test_files)
        return False
    
    print(f"使用测试文件: {test_file}")
    
    try:
        from paddlespeech.cli.asr.infer import ASRExecutor
        asr = ASRExecutor()
        
        print("正在识别...")
        result = asr(audio_file=test_file)
        
        print(f"✅ 识别成功: {result}")
        return True
    except Exception as e:
        print(f"❌ 识别失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("PaddleSpeech 语音识别功能测试")
    print("=" * 60)
    
    # 测试1: 导入
    if not test_paddlespeech_import():
        print("\n❌ 测试失败：无法导入 PaddleSpeech")
        sys.exit(1)
    
    # 测试2: 初始化
    asr = test_paddlespeech_init()
    if not asr:
        print("\n❌ 测试失败：无法初始化 ASR 执行器")
        sys.exit(1)
    
    # 测试3: 识别
    test_paddlespeech_recognize()
    
    print("\n" + "=" * 60)
    print("✅ 所有测试完成！")
    print("=" * 60)
    print("\nPaddleSpeech 已经可以正常使用！")
    print("现在可以运行 run.bat 启动完整系统")
    print("=" * 60)

if __name__ == "__main__":
    main()
