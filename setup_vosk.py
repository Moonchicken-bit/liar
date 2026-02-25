#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
下载和配置 Vosk 中文语音识别模型
"""

import os
import sys
import zipfile
import requests
from tqdm import tqdm

# Vosk 中文模型列表
MODELS = {
    'small': {
        'name': 'vosk-model-small-cn-0.22',
        'url': 'https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip',
        'size': '42 MB',
        'description': '小型模型，快速但准确度较低'
    },
    'medium': {
        'name': 'vosk-model-cn-0.22',
        'url': 'https://alphacephei.com/vosk/models/vosk-model-cn-0.22.zip',
        'size': '1.3 GB',
        'description': '标准模型，平衡速度和准确度（推荐）'
    }
}

def download_file(url, filename):
    """下载文件并显示进度"""
    print(f"正在下载: {filename}")
    print(f"URL: {url}")
    
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        total_size = int(response.headers.get('content-length', 0))
        
        with open(filename, 'wb') as f:
            with tqdm(total=total_size, unit='B', unit_scale=True) as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        pbar.update(len(chunk))
        
        print(f"✅ 下载完成: {filename}")
        return True
        
    except Exception as e:
        print(f"❌ 下载失败: {e}")
        return False

def extract_zip(zip_path, extract_to='.'):
    """解压 ZIP 文件"""
    print(f"正在解压: {zip_path}")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        
        print(f"✅ 解压完成")
        return True
        
    except Exception as e:
        print(f"❌ 解压失败: {e}")
        return False

def setup_vosk_model(model_type='small'):
    """下载并配置 Vosk 模型"""
    print("=" * 60)
    print("Vosk 中文语音识别模型配置")
    print("=" * 60)
    
    if model_type not in MODELS:
        print(f"错误：未知的模型类型 '{model_type}'")
        print(f"可用的模型：{list(MODELS.keys())}")
        return False
    
    model_info = MODELS[model_type]
    model_name = model_info['name']
    model_url = model_info['url']
    
    print(f"\n模型：{model_name}")
    print(f"大小：{model_info['size']}")
    print(f"说明：{model_info['description']}")
    print()
    
    # 检查模型是否已存在
    if os.path.exists(model_name):
        print(f"✅ 模型已存在: {model_name}")
        return True
    
    # 下载模型
    zip_filename = f"{model_name}.zip"
    
    if not os.path.exists(zip_filename):
        print("开始下载模型...")
        if not download_file(model_url, zip_filename):
            return False
    else:
        print(f"✅ 模型文件已存在: {zip_filename}")
    
    # 解压模型
    if not extract_zip(zip_filename):
        return False
    
    # 删除 ZIP 文件（可选）
    try:
        os.remove(zip_filename)
        print(f"✅ 已删除临时文件: {zip_filename}")
    except:
        pass
    
    print("\n" + "=" * 60)
    print("✅ Vosk 模型配置完成！")
    print("=" * 60)
    print(f"\n模型路径: {os.path.abspath(model_name)}")
    print("\n现在可以使用 Vosk 进行离线语音识别了！")
    
    return True

def test_vosk():
    """测试 Vosk 识别"""
    print("\n" + "=" * 60)
    print("测试 Vosk 语音识别")
    print("=" * 60)
    
    try:
        from vosk import Model, KaldiRecognizer
        import wave
        import json
        
        # 查找模型
        model_path = None
        for model_type in ['small', 'medium']:
            model_name = MODELS[model_type]['name']
            if os.path.exists(model_name):
                model_path = model_name
                break
        
        if not model_path:
            print("❌ 未找到 Vosk 模型")
            print("请先运行模型下载")
            return False
        
        print(f"使用模型: {model_path}")
        print("正在加载模型...")
        
        model = Model(model_path)
        print("✅ 模型加载成功")
        
        # 测试识别
        test_file = 'test_segment.wav'
        if not os.path.exists(test_file):
            print(f"⚠️ 测试文件不存在: {test_file}")
            return True
        
        print(f"\n测试文件: {test_file}")
        
        wf = wave.open(test_file, "rb")
        
        if wf.getnchannels() != 1:
            print("❌ 音频必须是单声道")
            return False
        
        rec = KaldiRecognizer(model, wf.getframerate())
        rec.SetWords(True)
        
        print("正在识别...")
        
        result_text = ""
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                if 'text' in result:
                    result_text += result['text'] + " "
        
        # 获取最终结果
        final_result = json.loads(rec.FinalResult())
        if 'text' in final_result:
            result_text += final_result['text']
        
        result_text = result_text.strip()
        
        if result_text:
            print(f"✅ 识别成功: \"{result_text}\"")
        else:
            print("⚠️ 识别结果为空（可能是测试音频没有语音内容）")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("Vosk 离线语音识别配置工具")
    print("=" * 60)
    
    print("\n可用的模型：")
    for key, info in MODELS.items():
        print(f"  {key}: {info['name']} ({info['size']})")
        print(f"      {info['description']}")
    
    print("\n推荐使用 'small' 模型（快速下载，适合测试）")
    print("如果需要更高准确度，可以使用 'medium' 模型")
    
    # 默认使用小型模型
    model_type = 'small'
    
    print(f"\n将下载 '{model_type}' 模型...")
    print("按 Ctrl+C 取消\n")
    
    try:
        if setup_vosk_model(model_type):
            # 测试识别
            test_vosk()
    except KeyboardInterrupt:
        print("\n\n已取消")
        sys.exit(0)

if __name__ == '__main__':
    main()
