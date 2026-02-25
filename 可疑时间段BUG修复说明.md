# 可疑时间段功能修复说明

## 问题描述
用户报告PDF报告中「四、前10个最可疑时间段」部分显示"暂无有效时间线分析数据（数据格式异常）"。

## 问题原因
1. **数据格式不匹配**：`judgment_model.get_timeline_analysis()` 返回的是字典格式（包含 `suspicious_periods` 等键），但 PDF 生成器期望的是列表格式。

2. **缺少详细指标**：生成的可疑时间段数据缺少 PDF 生成器所需的详细指标字段，如：
   - `blink_rate`（眨眼频率）
   - `au12`（微笑动作单元）
   - `hand_to_face`（手接触面部）
   - `posture_change`（姿势变化）
   - `heart_rate`（心率）
   等

## 修复内容

### 1. 修复 `gui.py` (第1066-1073行)
**问题**：直接传递字典格式的 `timeline_analysis` 给 PDF 生成器

**修复**：提取字典中的 `suspicious_periods` 列表
```python
# 获取时间线分析
timeline_analysis_dict = self.judgment_model.get_timeline_analysis() or {}

# 提取可疑时间段列表（PDF生成器需要列表格式）
if isinstance(timeline_analysis_dict, dict):
    timeline_analysis = timeline_analysis_dict.get('suspicious_periods', [])
else:
    timeline_analysis = []
```

### 2. 修复 `judgment_model.py` - timeline_data (第730-762行)
**问题**：`timeline_data` 缺少 `au12`、body 和 heart 相关字段

**修复**：添加完整的字段集
```python
# 提取动作单元
action_units = facial_metrics.get('action_units', {})

timeline_data = {
    'timestamp': current_time,
    'credibility': credibility,
    'eye_abnormality': eye_abnormality,
    'facial_abnormality': facial_abnormality,
    'audio_abnormality': audio_abnormality,
    'blink_rate': eye_metrics.get('blink_rate', 0),
    'gaze_direction': eye_metrics.get('gaze_direction', 'center'),
    'pupil_change_rate': eye_metrics.get('pupil_change_rate', 0),
    'au4': action_units.get('AU4', 0),
    'au12': action_units.get('AU12', 0),  # 新增
    'au14': action_units.get('AU14', 0),
    'au15': action_units.get('AU15', 0),
    'au23': action_units.get('AU23', 0),
    'pitch_change': audio_metrics.get('pitch', {}).get('pitch_change', 0),
    'pause_count': audio_metrics.get('pause', {}).get('pause_count', 0),
    'avg_pause_duration': audio_metrics.get('pause', {}).get('avg_pause_duration', 0)
}

# 如果有body_metrics和heart_metrics，也添加进去
if body_metrics:
    timeline_data['body_abnormality'] = body_metrics.get('abnormality_score', 0)
    timeline_data['hand_to_face'] = body_metrics.get('hand_to_face', 0)
    timeline_data['posture_change'] = body_metrics.get('posture_change', 0)

if heart_metrics:
    timeline_data['heart_abnormality'] = heart_metrics.get('abnormality_score', 0)
    timeline_data['heart_rate'] = heart_metrics.get('heart_rate', 0)
```

### 3. 修复 `judgment_model.py` - analyze_timeline (第194-241行)
**问题**：生成的 `suspicious_period` 缺少详细指标

**修复**：从 `window_data` 计算并添加所有需要的字段
```python
# 计算窗口内的详细指标平均值（用于PDF报告）
avg_blink_rate = np.mean([d.get('blink_rate', 0) for d in window_data])
avg_pupil_change = np.mean([d.get('pupil_change_rate', 0) for d in window_data])
avg_au4 = np.mean([d.get('au4', 0) for d in window_data])
avg_au12 = np.mean([d.get('au12', 0) for d in window_data])  # 新增
avg_au14 = np.mean([d.get('au14', 0) for d in window_data])
avg_au15 = np.mean([d.get('au15', 0) for d in window_data])
avg_au23 = np.mean([d.get('au23', 0) for d in window_data])
avg_pitch_change = np.mean([d.get('pitch_change', 0) for d in window_data])
avg_pause_count = np.mean([d.get('pause_count', 0) for d in window_data])
avg_body_abnormality = np.mean([d.get('body_abnormality', 0) for d in window_data])  # 新增
avg_heart_abnormality = np.mean([d.get('heart_abnormality', 0) for d in window_data])  # 新增
avg_hand_to_face = np.mean([d.get('hand_to_face', 0) for d in window_data])  # 新增
avg_posture_change = np.mean([d.get('posture_change', 0) for d in window_data])  # 新增
avg_heart_rate = np.mean([d.get('heart_rate', 0) for d in window_data])  # 新增

# 获取最常见的凝视方向
gaze_directions = [d.get('gaze_direction', 'center') for d in window_data]
most_common_gaze = max(set(gaze_directions), key=gaze_directions.count)

suspicious_period = {
    'start_time': start_time,
    'end_time': end_time,
    'duration': end_time - start_time,
    'credibility': avg_credibility,
    'eye_abnormality': avg_eye_abnormality,
    'facial_abnormality': avg_facial_abnormality,
    'audio_abnormality': avg_audio_abnormality,
    'body_abnormality': avg_body_abnormality,  # 新增
    'heart_abnormality': avg_heart_abnormality,  # 新增
    'evidence': evidence,
    'severity': self.calculate_severity(...),
    # 添加详细指标（供PDF报告使用）
    'blink_rate': avg_blink_rate,
    'pupil_change': avg_pupil_change,
    'gaze_direction': most_common_gaze,
    'au4': avg_au4,
    'au12': avg_au12,  # 新增
    'au14': avg_au14,
    'au15': avg_au15,
    'au23': avg_au23,
    'pitch_change': avg_pitch_change,
    'pause_count': avg_pause_count,
    'hand_to_face': avg_hand_to_face,  # 新增
    'posture_change': avg_posture_change,  # 新增
    'heart_rate': avg_heart_rate  # 新增
}
```

## 测试结果
✓ 语法检查通过
✓ PDF生成成功（316329字节）
✓ 可疑时间段数据正常显示（5个时间段）
✓ 主程序启动成功

## 修复的文件
1. `gui.py` - 数据格式转换
2. `judgment_model.py` - 添加详细指标字段

## 验证方法
1. 运行系统进行至少30秒的分析
2. 点击"生成学术报告"按钮
3. 打开生成的PDF文件
4. 检查「四、前10个最可疑时间段」部分是否正常显示时间段数据

## 注意事项
- 系统需要至少分析30秒才能生成足够的时间线数据
- 可疑时间段按可信度从低到高排序（可信度越低越可疑）
- 每个时间段会显示详细的异常描述和具体指标值

---
修复日期：2024年11月
修复者：AI Assistant

