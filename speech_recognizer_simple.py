"""
简化版语音识别模块
使用SpeechRecognition库（支持多种引擎）
"""

import os
import time
from typing import Optional


class SpeechRecognizer:
    """简化版语音识别器"""
    
    def __init__(self):
        """初始化语音识别器"""
        self.recognizer = None
        self.is_initialized = False
        self.use_paddle = False
        self.use_vosk = False
        
        print("[语音识别] 正在初始化...")
        self._initialize()
    
    def _initialize(self):
        """初始化语音识别"""
        # 尝试方案1：Vosk（离线，最佳）
        try:
            from vosk import Model
            import os
            
            # 查找模型
            model_paths = [
                'vosk-model-small-cn-0.22',
                'vosk-model-cn-0.22',
            ]
            
            model_path = None
            for path in model_paths:
                if os.path.exists(path):
                    model_path = path
                    break
            
            if model_path:
                print(f"[语音识别] 加载 Vosk 模型: {model_path}")
                self.recognizer = Model(model_path)
                self.use_paddle = False
                self.use_vosk = True
                self.is_initialized = True
                print("[语音识别] Vosk 初始化成功（完全离线）")
                return
            else:
                print("[语音识别] Vosk 模型未找到，尝试其他方案...")
        except ImportError:
            print("[语音识别] Vosk 未安装，尝试其他方案...")
        except Exception as e:
            print(f"[语音识别] Vosk 初始化失败: {e}")
        
        # 尝试方案2：PaddleSpeech（离线，备用）
        try:
            from paddlespeech.cli.asr.infer import ASRExecutor
            self.recognizer = ASRExecutor()
            self.use_paddle = True
            self.use_vosk = False
            self.is_initialized = True
            print("[语音识别] PaddleSpeech初始化成功（离线识别）")
            return
        except ImportError:
            print("[语音识别] PaddleSpeech未安装，尝试备用方案...")
        except Exception as e:
            print(f"[语音识别] PaddleSpeech初始化失败: {e}")
        
        # 方案3：SpeechRecognition（在线，最后备用）
        try:
            import speech_recognition as sr
            self.recognizer = sr.Recognizer()
            self.use_paddle = False
            self.use_vosk = False
            self.is_initialized = True
            print("[语音识别] SpeechRecognition初始化成功（在线识别）")
            print("[语音识别] 注意：需要网络连接")
            return
        except ImportError:
            print("[语音识别] SpeechRecognition未安装")
            print("[语音识别] 请运行: pip install SpeechRecognition")
        except Exception as e:
            print(f"[语音识别] SpeechRecognition初始化失败: {e}")
        
        # 都失败了
        print("[语音识别] 所有识别引擎初始化失败")
        print("[语音识别] 将使用占位符文本")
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
            print("[语音识别] 识别器未初始化，返回占位符")
            return None
        
        if not os.path.exists(audio_path):
            print(f"[语音识别] 文件不存在: {audio_path}")
            return None
        
        try:
            if self.use_vosk:
                return self._recognize_with_vosk(audio_path)
            elif self.use_paddle:
                return self._recognize_with_paddle(audio_path)
            else:
                return self._recognize_with_sr(audio_path)
        except Exception as e:
            print(f"[语音识别] 识别失败: {e}")
            return None
    
    def _recognize_with_vosk(self, audio_path: str) -> Optional[str]:
        """使用 Vosk 识别"""
        try:
            from vosk import KaldiRecognizer
            import wave
            import json
            
            print(f"[语音识别] 使用 Vosk 识别: {audio_path}")
            start_time = time.time()
            
            # 打开音频文件
            wf = wave.open(audio_path, "rb")
            
            # 检查音频格式
            if wf.getnchannels() != 1:
                print("[语音识别] 警告: 音频不是单声道")
                wf.close()
                # 尝试转换
                audio_path = self._convert_to_mono(audio_path)
                if not audio_path:
                    return None
                wf = wave.open(audio_path, "rb")
            
            # 创建识别器
            rec = KaldiRecognizer(self.recognizer, wf.getframerate())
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
            print(f"[语音识别] Vosk 识别失败: {e}")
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
    
    def _recognize_with_paddle(self, audio_path: str) -> Optional[str]:
        """使用PaddleSpeech识别"""
        try:
            print(f"[语音识别] 使用PaddleSpeech识别: {audio_path}")
            start_time = time.time()
            
            result = self.recognizer(
                audio_file=audio_path,
                device='cpu',
                lang='zh',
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
            print(f"[语音识别] PaddleSpeech识别失败: {e}")
            print("[语音识别] 尝试使用 Google 在线识别作为备用...")
            # 尝试使用 Google 识别作为备用
            try:
                return self._recognize_with_sr(audio_path)
            except:
                return None
    
    def _recognize_with_sr(self, audio_path: str) -> Optional[str]:
        """使用SpeechRecognition识别"""
        try:
            import speech_recognition as sr
            
            print(f"[语音识别] 使用Google识别: {audio_path}")
            start_time = time.time()
            
            # 创建新的识别器
            recognizer = sr.Recognizer()
            
            # 读取音频文件
            with sr.AudioFile(audio_path) as source:
                audio_data = recognizer.record(source)
            
            # 使用Google识别（免费，需要网络）
            try:
                result = recognizer.recognize_google(audio_data, language='zh-CN')
                elapsed_time = time.time() - start_time
                print(f"[语音识别] 识别成功 (耗时{elapsed_time:.1f}秒): \"{result}\"")
                return result
            except sr.UnknownValueError:
                print("[语音识别] 无法识别语音内容")
                return None
            except sr.RequestError as e:
                print(f"[语音识别] 网络请求失败: {e}")
                print("[语音识别] 提示：需要网络连接才能使用Google识别")
                return None
        except Exception as e:
            print(f"[语音识别] SpeechRecognition识别失败: {e}")
            return None


# 测试代码
if __name__ == '__main__':
    print("测试语音识别...")
    
    recognizer = SpeechRecognizer()
    
    if recognizer.is_initialized:
        print(f"\n识别引擎: {'PaddleSpeech (离线)' if recognizer.use_paddle else 'Google (在线)'}")
        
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
        print("\n请安装以下任一方案：")
        print("  方案1（推荐）: pip install paddlespeech")
        print("  方案2（备用）: pip install SpeechRecognition")
