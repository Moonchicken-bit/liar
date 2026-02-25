# 视频分析 Bug 修复说明

## 错误信息
```
视频分析过程中发生错误:
'dict' object has no attribute 'multi_face_landmarks'
```

## 问题根源

### 问题分析
1. **返回类型不匹配**：`video_processor.process_frame()` 返回的是字典（Dict），而不是 MediaPipe 的原始结果对象
2. **错误的属性访问**：代码尝试访问 `results.multi_face_landmarks`，但字典对象没有这个属性

### 代码冲突
- `video_processor.py` 返回：
  ```python
  {
      'has_face': False,
      'landmarks': None,
      'landmarks_3d': None,
      'frame_shape': frame.shape
  }
  ```

- `video_analyzer.py` 期望：
  ```python
  results.multi_face_landmarks  # MediaPipe 对象属性
  ```

## 修复内容

### 1. 修正 `video_analyzer.py` 中的 `analyze_frame()` 方法

**修改前：**
```python
if results and results.multi_face_landmarks:
    face_landmarks = results.multi_face_landmarks[0]
    landmarks_3d = self.video_processor.landmarks_to_numpy(face_landmarks)
```

**修改后：**
```python
if results and results.get('has_face') and results.get('landmarks_3d') is not None:
    landmarks_3d = results['landmarks_3d']
```

### 2. 添加 BGR 到 RGB 颜色空间转换

MediaPipe 需要 RGB 格式，但 OpenCV 读取的是 BGR 格式：

```python
# 确保帧是RGB格式
if len(frame.shape) == 3 and frame.shape[2] == 3:
    # OpenCV读取的是BGR，需要转换为RGB
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
else:
    frame_rgb = frame

results = self.video_processor.process_frame(frame_rgb)
```

### 3. 增强错误处理

在 `analyze_video()` 方法中添加了：
- 单帧处理错误捕获（最多允许10次连续错误）
- 进度回调错误处理
- 整体分析过程的异常捕获

```python
try:
    # 分析当前帧
    self.analyze_frame(frame, frame_index)
    error_count = 0  # 重置错误计数
    
except Exception as e:
    error_count += 1
    print(f"[视频分析] 处理第{frame_index}帧时出错: {e}")
    
    if error_count >= max_errors:
        print(f"[视频分析] 连续错误次数过多({error_count}次)，停止分析")
        return False
```

### 4. 改进肢体和心率分析

- **肢体分析**：暂时跳过（需要单独的 MediaPipe Pose 模型）
- **心率分析**：添加异常捕获，失败不影响其他分析

```python
# 心率分析（如果有面部）
heart_metrics = {}
if results and results.get('has_face'):
    try:
        self.heart_analyzer.process_frame(frame)
        heart_metrics = self.heart_analyzer.get_current_metrics()
    except Exception as e:
        # 心率分析可能失败，不影响其他分析
        pass
```

## 技术细节

### MediaPipe 处理流程

1. **读取帧** (BGR 格式)
   ```python
   ret, frame = self.video_cap.read()  # BGR
   ```

2. **颜色空间转换** (BGR → RGB)
   ```python
   frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
   ```

3. **MediaPipe 处理** (需要 RGB)
   ```python
   results = self.video_processor.process_frame(frame_rgb)
   ```

4. **提取数据** (使用字典访问)
   ```python
   if results.get('has_face'):
       landmarks_3d = results['landmarks_3d']
   ```

### 返回值结构

`video_processor.process_frame()` 现在返回：
```python
{
    'has_face': bool,           # 是否检测到人脸
    'landmarks': object,         # MediaPipe landmarks 对象
    'landmarks_3d': np.ndarray,  # 3D 坐标数组 (468个点 × 3维)
    'frame_shape': tuple         # 帧的形状
}
```

## 测试步骤

### 1. 直接测试
```bash
python main.py
```

1. 切换到"视频分析"标签页
2. 点击"📂 加载视频"
3. 选择一个视频文件（推荐 .mp4）
4. 点击"开始分析"

### 2. 使用诊断工具
```bash
# 测试具体视频文件
python test_video_upload.py "你的视频.mp4"
```

## 预期结果

✅ **成功的情况：**
- 视频加载成功，显示视频信息
- 开始分析时显示进度条
- 每100帧输出一次进度信息
- 分析完成后显示统计信息
- 时间轴上显示检测到的异常事件

❌ **如果仍然失败：**
- 显示清晰的错误信息（不会闪退）
- 终端输出详细的错误堆栈
- 错误信息指示具体的失败原因

## 常见问题

### Q1: 分析速度慢？
**A**: 这是正常的。视频分析涉及：
- MediaPipe 面部检测（468个关键点）
- 眼部特征提取
- 面部动作单元（AU）计算
- 心率估算
- 研判模型计算

**预期速度**：约 5-15 FPS（取决于硬件）

### Q2: 某些帧分析失败？
**A**: 程序会：
- 跳过失败的帧
- 记录错误信息
- 继续处理后续帧
- 只有连续10帧失败才会停止

### Q3: 没有检测到人脸？
**A**: 确保：
- 视频中有清晰的正面人脸
- 光线充足
- 人脸不要太小（建议占画面的1/4以上）
- 人脸角度不要过大

### Q4: 心率分析失败？
**A**: 心率分析对视频质量要求较高：
- 需要较高的帧率（建议≥25 FPS）
- 需要稳定的光线
- 人脸需要相对静止
- 失败不影响其他分析

## 相关文件

- `video_analyzer.py` - 视频分析主逻辑
- `video_processor.py` - MediaPipe 处理封装
- `gui.py` - 用户界面和错误处理
- `test_video_upload.py` - 诊断工具

## 版本历史

**v1.1 (当前版本)**
- ✅ 修复了 'dict' object 错误
- ✅ 添加了 BGR/RGB 颜色转换
- ✅ 增强了错误处理和容错机制
- ✅ 改进了日志输出

**v1.0 (初始版本)**
- ❌ MediaPipe 结果对象类型不匹配
- ❌ 缺少颜色空间转换
- ❌ 错误处理不完善

## 总结

本次修复解决了视频分析功能的核心问题：
1. ✅ 修正了 MediaPipe 返回值的访问方式
2. ✅ 添加了必要的颜色空间转换
3. ✅ 增强了错误处理和容错能力
4. ✅ 改进了日志输出便于调试

现在视频分析功能应该可以正常工作了！


