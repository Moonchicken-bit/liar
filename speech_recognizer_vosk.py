#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Vosk 离线语音识别模块
完全离线，不需要网络连接
"""

import os
import json
import wave
import time
from typing import Optional


class SpeechRecognizer:
    """Vosk 离线语音识别器"""
    
    def __init__(self):
        """初始化语音识别器"""
        self.model = None
        self.is_initialized = False
        self.model_path = None
        
        print("[语音识别] 正在初始化 Vosk...")
        self._initialize()
    
    def _initialize(self):
        """初始化 Vosk"""
        try:
            from vosk import Model
            
            # 查找模型
            model_paths = [
                'vosk-model-small-cn-0.22',  # 小型模型
                'vosk-model-cn-0.22',         # 标准模型
            ]
            
            for path in model_paths:
                if os.path.exists(path):
                    self.model_path = path
                    break
            
            if not self.model_path:
                print("[语音识别] 错误: 未找到 Vosk 模型")
                print("[语音识别] 请运行: python setup_vosk.py")
                self.is_initialized = False
                return
            
            print(f"[语音识别] 加载模型: {self.model_path}")
            self.model = Model(self.model_path)
            
            self.is_initialized = True
            print("[语音识别] Vosk 初始化成功（完全离线）")
            
        except ImportError:
            print("[语音识别] 错误: Vosk 未安装")
            print("[语音识别] 请运行: pip install vosk")
            self.is_initialized = False
            
        except Exception as e:
            print(f"[语音识别] 初始化失败: {e}")
            self.is_initialized = False
    
    def recognize_audio_file(self, audio_path: str) -> Optional[str]:
        """
        识别音频文件
        
        Args:
            audio_path: 音频文件路径（WAV格式）
            
        Returns:
            str: 识别结果文本，失败返回None
        """
        if not self.is_initialized:
            print("[语音识别] 识别器未初始化")
            return None
        
        if not os.path.exists(audio_path):
            print(f"[语音识别] 文件不存在: {audio_path}")
            return None
        
        try:
            from vosk import KaldiRecognizer
            
            print(f"[语音识别] 正在识别: {audio_path}")
            start_time = time.time()
            
            # 打开音频文件
            wf = wave.open(audio_path, "rb")
            
            # 检查音频格式
            if wf.getnchannels() != 1:
                print("[语音识别] 警告: 音频不是单声道，尝试转换...")
                # 如果不是单声道，尝试转换
                wf.close()
                audio_path = self._convert_to_mono(audio_path)
                if not audio_path:
                    return None
                wf = wave.open(audio_path, "rb")
            
            # 创建识别器
            rec = KaldiRecognizer(self.model, wf.getframerate())
            rec.SetWords(True)
            
            # 识别音频
            result_text = ""
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                if rec.AcceptWaveform(data):
                    result = json.loads(rec.Result())
                    if 'text' in result and result['text']:
                        result_text += result['text'] + " "
            
            # 获取最终结果
            final_result = json.loads(rec.FinalResult())
            if 'text' in final_result and final_result['text']:
                result_text += final_result['text']
            
            wf.close()
            
            result_text = result_text.strip()
            elapsed_time = time.time() - start_time
            
            if result_text:
                print(f"[语音识别] 识别成功 (耗时{elapsed_time:.1f}秒): \"{result_text}\"")
                return result_text
            else:
                print(f"[语音识别] 识别结果为空 (耗时{elapsed_time:.1f}秒)")
                return None
                
        except Exception as e:
            print(f"[语音识别] 识别失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def _convert_to_mono(self, audio_path: str) -> Optional[str]:
        """将音频转换为单声道"""
        try:
            import soundfile as sf
            
            print("[语音识别] 转换音频为单声道...")
            
            # 读取音频
            data, samplerate = sf.read(audio_path)
            
            # 如果是多声道，转换为单声道
            if len(data.shape) > 1:
                data = data.mean(axis=1)
            
            # 保存为临时文件
            temp_path = audio_path.replace('.wav', '_mono.wav')
            sf.write(temp_path, data, samplerate)
            
            print(f"[语音识别] 转换完成: {temp_path}")
            return temp_path
            
        except Exception as e:
            print(f"[语音识别] 转换失败: {e}")
            return None


# 测试代码
if __name__ == '__main__':
    print("测试 Vosk 语音识别...")
    
    recognizer = SpeechRecognizer()
    
    if recognizer.is_initialized:
        print(f"\n识别引擎: Vosk (完全离线)")
        print(f"模型路径: {recognizer.model_path}")
        
        # 测试识别
        test_file = 'test_segment.wav'
        if os.path.exists(test_file):
            result = recognizer.recognize_audio_file(test_file)
            print(f"\n识别结果: {result}")
        else:
            print(f"\n测试文件不存在: {test_file}")
            print("请先运行 audio_recorder.py 生成测试音频")
    else:
        print("\n语音识别器初始化失败")
        print("\n请确保已安装 Vosk 并下载了模型:")
        print("  1. pip install vosk")
        print("  2. python setup_vosk.py")
