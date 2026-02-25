"""
测试眨眼检测灵敏度
"""

import cv2
import time
from eye_analyzer import EyeAnalyzer
from video_processor import VideoProcessor

def test_blink_detection():
    """测试眨眼检测"""
    print("="*60)
    print("眨眼检测测试")
    print("="*60)
    print("\n请按照提示进行测试：")
    print("1. 正常眨眼10次")
    print("2. 观察控制台输出")
    print("3. 按 'q' 退出")
    print("\n开始测试...")
    
    # 初始化
    video_processor = VideoProcessor()
    eye_analyzer = EyeAnalyzer()
    
    blink_count = 0
    start_time = time.time()
    
    while True:
        ret, frame = video_processor.read_frame()
        if not ret:
            print("无法读取视频帧")
            break
        
        # 转换为BGR（如果需要）
        if len(frame.shape) == 3 and frame.shape[2] == 3:
            bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        else:
            bgr_frame = frame
        
        # 处理帧
        result_frame, metrics = eye_analyzer.process_frame(bgr_frame)
        
        # 显示信息
        elapsed = time.time() - start_time
        blink_rate = metrics.get('blink_rate', 0)
        blink_count = metrics.get('blink_count', 0)
        
        # 在画面上显示信息
        cv2.putText(result_frame, f"Blink Count: {blink_count}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(result_frame, f"Blink Rate: {blink_rate:.1f}/min", (10, 70),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(result_frame, f"Time: {elapsed:.1f}s", (10, 110),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # 显示画面
        cv2.imshow('Blink Detection Test', result_frame)
        
        # 按q退出
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # 清理
    cv2.destroyAllWindows()
    video_processor.release()
    
    # 显示结果
    print("\n" + "="*60)
    print("测试结果")
    print("="*60)
    print(f"测试时长: {elapsed:.1f}秒")
    print(f"检测到的眨眼次数: {blink_count}")
    print(f"平均眨眼频率: {blink_rate:.1f}次/分钟")
    
    if blink_count >= 8:
        print("\n✓ 眨眼检测灵敏度正常")
    elif blink_count >= 5:
        print("\n⚠ 眨眼检测灵敏度偏低")
    else:
        print("\n✗ 眨眼检测灵敏度过低")
    
    print("\n提示：")
    print("- 确保光线充足")
    print("- 正面对摄像头")
    print("- 距离适中（50-100cm）")
    print("- 正常眨眼，不要太快或太慢")

if __name__ == '__main__':
    try:
        test_blink_detection()
    except KeyboardInterrupt:
        print("\n\n测试中断")
    except Exception as e:
        print(f"\n测试出错: {e}")
        import traceback
        traceback.print_exc()
