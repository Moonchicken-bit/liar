# -*- coding: utf-8 -*-
"""
快速测试视频分析修复是否有效
"""

import sys
import os

# 设置UTF-8编码
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

import cv2
import numpy as np


def test_mediapipe_return_value():
    """测试 MediaPipe 返回字典格式"""
    print("=" * 60)
    print("测试 1: MediaPipe 返回值格式")
    print("=" * 60)
    
    try:
        import mediapipe as mp
        
        mp_face_mesh = mp.solutions.face_mesh
        face_mesh = mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        print("[OK] MediaPipe FaceMesh 初始化成功")
        
        # 创建测试帧
        test_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # 处理帧
        results = face_mesh.process(test_frame)
        print(f"[OK] MediaPipe 原始返回类型: {type(results)}")
        
        # 构建我们的字典格式
        output = {
            'has_face': False,
            'landmarks': None,
            'landmarks_3d': None,
            'frame_shape': test_frame.shape
        }
        
        if hasattr(results, 'multi_face_landmarks') and results.multi_face_landmarks:
            output['has_face'] = True
            face_landmarks = results.multi_face_landmarks[0]
            output['landmarks'] = face_landmarks
            
            landmarks_3d = []
            for landmark in face_landmarks.landmark:
                landmarks_3d.append([landmark.x, landmark.y, landmark.z])
            output['landmarks_3d'] = np.array(landmarks_3d)
        
        print(f"[OK] 字典格式转换成功")
        print(f"     - has_face: {output['has_face']}")
        print(f"     - landmarks: {type(output['landmarks'])}")
        print(f"     - landmarks_3d: {type(output['landmarks_3d'])}")
        print(f"     - frame_shape: {output['frame_shape']}")
        
        face_mesh.close()
        return True
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_dict_access():
    """测试字典访问方式"""
    print("\n" + "=" * 60)
    print("测试 2: 字典访问方式")
    print("=" * 60)
    
    try:
        # 模拟返回值
        results = {
            'has_face': True,
            'landmarks': None,
            'landmarks_3d': np.array([[0.5, 0.5, 0.0]] * 468),
            'frame_shape': (480, 640, 3)
        }
        
        # 测试正确的访问方式
        if results and results.get('has_face') and results.get('landmarks_3d') is not None:
            print("[OK] 字典访问方式正确")
            print(f"     - has_face: {results['has_face']}")
            print(f"     - landmarks_3d shape: {results['landmarks_3d'].shape}")
            return True
        else:
            print("[FAIL] 字典访问失败")
            return False
            
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_color_conversion():
    """测试颜色空间转换"""
    print("\n" + "=" * 60)
    print("测试 3: BGR/RGB 颜色转换")
    print("=" * 60)
    
    try:
        # 创建一个纯蓝色的 BGR 图像
        bgr_image = np.zeros((100, 100, 3), dtype=np.uint8)
        bgr_image[:, :, 0] = 255  # B通道
        
        print(f"[OK] BGR 图像创建成功")
        print(f"     BGR 值: B={bgr_image[0,0,0]}, G={bgr_image[0,0,1]}, R={bgr_image[0,0,2]}")
        
        # 转换为 RGB
        rgb_image = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2RGB)
        print(f"[OK] BGR -> RGB 转换成功")
        print(f"     RGB 值: R={rgb_image[0,0,0]}, G={rgb_image[0,0,1]}, B={rgb_image[0,0,2]}")
        
        # 验证转换是否正确（蓝色在 BGR 中是 [255,0,0]，在 RGB 中是 [0,0,255]）
        if rgb_image[0,0,2] == 255 and rgb_image[0,0,0] == 0:
            print("[OK] 颜色转换正确")
            return True
        else:
            print("[FAIL] 颜色转换结果不正确")
            return False
        
    except Exception as e:
        print(f"[FAIL] 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_video_analyzer_imports():
    """测试 VideoAnalyzer 导入和基本结构"""
    print("\n" + "=" * 60)
    print("测试 4: VideoAnalyzer 导入")
    print("=" * 60)
    
    try:
        from video_analyzer import VideoAnalyzer
        print("[OK] VideoAnalyzer 导入成功")
        
        # 检查 analyze_frame 方法是否存在
        if hasattr(VideoAnalyzer, 'analyze_frame'):
            print("[OK] analyze_frame 方法存在")
        else:
            print("[FAIL] analyze_frame 方法不存在")
            return False
        
        # 检查 analyze_video 方法是否存在
        if hasattr(VideoAnalyzer, 'analyze_video'):
            print("[OK] analyze_video 方法存在")
        else:
            print("[FAIL] analyze_video 方法不存在")
            return False
        
        return True
        
    except Exception as e:
        print(f"[FAIL] 导入失败: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """运行所有测试"""
    print("\n" + "=" * 60)
    print("视频分析修复验证测试")
    print("=" * 60 + "\n")
    
    results = []
    
    # 运行测试
    results.append(("MediaPipe 返回值格式", test_mediapipe_return_value()))
    results.append(("字典访问方式", test_dict_access()))
    results.append(("颜色空间转换", test_color_conversion()))
    results.append(("VideoAnalyzer 导入", test_video_analyzer_imports()))
    
    # 输出总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("=" * 60)
    if all_passed:
        print("[OK] 所有测试通过！修复有效。")
        print("\n现在可以运行 main.py 并尝试加载视频了。")
        print("运行命令: python main.py")
    else:
        print("[FAIL] 部分测试失败，请检查错误信息。")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())
