#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
修复 PaddleSpeech 识别问题
尝试不同的模型和配置
"""

import os

def test_different_models():
    """测试不同的模型配置"""
    from paddlespeech.cli.asr.infer import ASRExecutor
    
    # 可用的模型列表
    models = [
        ('conformer_wenetspeech', 'zh', '16k'),  # 默认模型
        ('conformer_aishell', 'zh', '16k'),      # 备用模型1
        ('deepspeech2online_aishell', 'zh', '16k'),  # 备用模型2
    ]
    
    test_file = 'test_segment.wav'
    
    if not os.path.exists(test_file):
        print(f"测试文件不存在: {test_file}")
        return
    
    for model, lang, sample_rate in models:
        print("\n" + "=" * 60)
        print(f"测试模型: {model}")
        print("=" * 60)
        
        try:
            print(f"正在初始化 {model}...")
            asr = ASRExecutor()
            
            print(f"正在识别...")
            result = asr(
                audio_file=test_file,
                model=model,
                lang=lang,
                sample_rate=int(sample_rate.replace('k', '000')),
                device='cpu'
            )
            
            if result:
                print(f"✅ 识别成功: \"{result}\"")
                print(f"\n推荐使用模型: {model}")
                return model
            else:
                print(f"⚠️ 识别结果为空")
                
        except Exception as e:
            print(f"❌ 模型失败: {e}")
            continue
    
    print("\n" + "=" * 60)
    print("所有模型都失败了")
    print("=" * 60)
    return None

def test_simple_recognition():
    """测试最简单的识别方式"""
    print("\n" + "=" * 60)
    print("测试简单识别")
    print("=" * 60)
    
    try:
        from paddlespeech.cli.asr.infer import ASRExecutor
        
        print("初始化 ASR...")
        asr = ASRExecutor()
        
        test_file = 'test_segment.wav'
        if not os.path.exists(test_file):
            print(f"测试文件不存在: {test_file}")
            return False
        
        print(f"识别文件: {test_file}")
        
        # 最简单的调用方式
        result = asr(audio_file=test_file)
        
        if result:
            print(f"✅ 识别成功: \"{result}\"")
            return True
        else:
            print("⚠️ 识别结果为空")
            return False
            
    except Exception as e:
        print(f"❌ 识别失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == '__main__':
    print("PaddleSpeech 问题诊断")
    print("=" * 60)
    
    # 先测试简单识别
    if test_simple_recognition():
        print("\n✅ 简单识别成功！")
    else:
        print("\n尝试不同的模型...")
        best_model = test_different_models()
        
        if best_model:
            print(f"\n✅ 找到可用模型: {best_model}")
        else:
            print("\n❌ 所有尝试都失败了")
            print("\n可能的原因：")
            print("1. 音频文件格式不兼容")
            print("2. 模型文件损坏")
            print("3. PaddleSpeech 版本问题")
            print("\n建议：")
            print("1. 重新安装 PaddleSpeech")
            print("2. 使用 Google 在线识别作为备用")
