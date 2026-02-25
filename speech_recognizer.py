"""
PaddleSpeech语音识别模块
支持离线中文语音识别
"""

import os
import time
from typing import Optional


class SpeechRecognizer:
    """PaddleSpeech语音识别器"""
    
    def __init__(self):
        """初始化语音识别器"""
        self.asr_executor = None
        self.is_initialized = False
        
        print("[语音识别] 正在初始化PaddleSpeech...")
        self._initialize()
    
    def _initialize(self):
        """初始化PaddleSpeech ASR"""
        try:
            from paddlespeech.cli.asr.infer import ASRExecutor
            
            # 创建ASR执行器
            self.asr_executor = ASRExecutor()
            
            self.is_initialized = True
            print("[语音识别] PaddleSpeech初始化成功")
            
        except ImportError:
            print("[语音识别] 错误: PaddleSpeech未安装")
            print("[语音识别] 请运行: pip install paddlespeech")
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
            print(f"[语音识别] 正在识别: {audio_path}")
            start_time = time.time()
            
            # 执行语音识别
            result = self.asr_executor(
                audio_file=audio_path,
                device='cpu',  # 使用CPU（如果有GPU可改为'gpu'）
                lang='zh',     # 中文
                sample_rate=16000
            )
            
            elapsed_time = time.time() - start_time
            
            if result:
                print(f"[语音识别] 识别成功 (耗时{elapsed_time:.1f}秒): \"{result}\"")
                return result
            else:
                print("[语音识别] 识别结果为空")
                return None
                
        except Exception as e:
            print(f"[语音识别] 识别失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def recognize_audio_data(self, audio_data: bytes, sample_rate: int = 16000) -> Optional[str]:
        """
        识别音频数据（内存中的音频）
        
        Args:
            audio_data: 音频数据（WAV格式字节流）
            sample_rate: 采样率
            
        Returns:
            str: 识别结果文本，失败返回None
        """
        if not self.is_initialized:
            print("[语音识别] 识别器未初始化")
            return None
        
        try:
            # 保存到临时文件
            import tempfile
            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
                temp_path = temp_file.name
                temp_file.write(audio_data)
            
            # 识别
            result = self.recognize_audio_file(temp_path)
            
            # 删除临时文件
            try:
                os.remove(temp_path)
            except:
                pass
            
            return result
            
        except Exception as e:
            print(f"[语音识别] 识别音频数据失败: {e}")
            return None


# 测试代码
if __name__ == '__main__':
    print("测试PaddleSpeech语音识别...")
    
    recognizer = SpeechRecognizer()
    
    if recognizer.is_initialized:
        # 测试识别（需要有测试音频文件）
        test_file = 'test_segment.wav'
        if os.path.exists(test_file):
            result = recognizer.recognize_audio_file(test_file)
            print(f"\n识别结果: {result}")
        else:
            print(f"\n测试文件不存在: {test_file}")
            print("请先运行 audio_recorder.py 生成测试音频")
    else:
        print("\n语音识别器初始化失败")
        print("请确保已安装PaddleSpeech:")
        print("  pip install paddlespeech")
