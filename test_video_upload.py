"""
测试视频上传功能
诊断视频分析器是否能正常工作
"""

import sys
import os

def test_dependencies():
    """测试依赖项"""
    print("=" * 60)
    print("1. 检查依赖项")
    print("=" * 60)
    
    dependencies = {
        'cv2': 'opencv-python',
        'numpy': 'numpy',
        'mediapipe': 'mediapipe',
    }
    
    missing = []
    for module, package in dependencies.items():
        try:
            __import__(module)
            print(f"✓ {package} - 已安装")
        except ImportError:
            print(f"✗ {package} - 未安装")
            missing.append(package)
    
    if missing:
        print(f"\n缺少依赖项: {', '.join(missing)}")
        print(f"请运行: pip install {' '.join(missing)}")
        return False
    
    print("\n所有依赖项检查通过！")
    return True


def test_video_analyzer_init():
    """测试VideoAnalyzer初始化"""
    print("\n" + "=" * 60)
    print("2. 测试 VideoAnalyzer 初始化")
    print("=" * 60)
    
    try:
        from video_analyzer import VideoAnalyzer
        print("✓ VideoAnalyzer 导入成功")
        
        analyzer = VideoAnalyzer()
        print("✓ VideoAnalyzer 初始化成功")
        
        return True, analyzer
    except Exception as e:
        print(f"✗ VideoAnalyzer 初始化失败:")
        print(f"  错误: {e}")
        import traceback
        traceback.print_exc()
        return False, None


def test_opencv_video():
    """测试OpenCV视频读取"""
    print("\n" + "=" * 60)
    print("3. 测试 OpenCV 视频读取")
    print("=" * 60)
    
    try:
        import cv2
        print("✓ OpenCV 导入成功")
        
        # 测试摄像头
        print("\n尝试打开摄像头...")
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✓ 摄像头可以打开")
            cap.release()
        else:
            print("⚠ 摄像头无法打开（但不影响视频文件分析）")
        
        return True
    except Exception as e:
        print(f"✗ OpenCV 测试失败:")
        print(f"  错误: {e}")
        return False


def test_video_file_loading(video_path=None):
    """测试视频文件加载"""
    print("\n" + "=" * 60)
    print("4. 测试视频文件加载")
    print("=" * 60)
    
    if not video_path:
        print("未提供视频文件路径，跳过此测试")
        print("提示：运行时可以提供视频文件路径作为参数")
        print("例如: python test_video_upload.py test_video.mp4")
        return True
    
    if not os.path.exists(video_path):
        print(f"✗ 视频文件不存在: {video_path}")
        return False
    
    try:
        from video_analyzer import VideoAnalyzer
        
        print(f"正在加载视频: {video_path}")
        analyzer = VideoAnalyzer()
        
        if analyzer.load_video(video_path):
            print(f"✓ 视频加载成功")
            print(f"  时长: {analyzer.duration:.2f} 秒")
            print(f"  帧率: {analyzer.fps:.2f} FPS")
            print(f"  总帧数: {analyzer.total_frames}")
            
            # 测试读取第一帧
            frame = analyzer.get_frame(0)
            if frame is not None:
                print(f"✓ 成功读取第一帧")
                print(f"  帧尺寸: {frame.shape}")
            else:
                print(f"✗ 无法读取第一帧")
                return False
            
            analyzer.close()
            return True
        else:
            print(f"✗ 视频加载失败")
            return False
            
    except Exception as e:
        print(f"✗ 视频加载测试失败:")
        print(f"  错误: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("视频上传功能诊断工具")
    print("=" * 60)
    
    # 获取视频文件路径（如果提供）
    video_path = None
    if len(sys.argv) > 1:
        video_path = sys.argv[1]
    
    # 运行测试
    results = []
    
    # 1. 依赖项检查
    results.append(("依赖项检查", test_dependencies()))
    
    # 2. VideoAnalyzer初始化
    success, analyzer = test_video_analyzer_init()
    results.append(("VideoAnalyzer初始化", success))
    
    # 3. OpenCV测试
    results.append(("OpenCV测试", test_opencv_video()))
    
    # 4. 视频文件加载
    if video_path:
        results.append(("视频文件加载", test_video_file_loading(video_path)))
    
    # 输出总结
    print("\n" + "=" * 60)
    print("测试总结")
    print("=" * 60)
    
    all_passed = True
    for test_name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{test_name}: {status}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 60)
    if all_passed:
        print("所有测试通过！视频上传功能应该可以正常工作。")
        print("\n如果仍然闪退，请：")
        print("1. 查看终端输出的错误信息")
        print("2. 确保视频文件格式受支持（推荐 .mp4）")
        print("3. 确保视频文件没有损坏")
    else:
        print("部分测试失败，请根据上述错误信息修复问题。")
    print("=" * 60)
    
    return 0 if all_passed else 1


if __name__ == '__main__':
    sys.exit(main())


