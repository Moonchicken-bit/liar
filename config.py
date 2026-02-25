"""
配置文件 - 系统参数和阈值设定
基于多项已发表的学术研究设定初始参数
"""

# 视频参数
CAMERA_INDEX = 0
VIDEO_WIDTH = 640
VIDEO_HEIGHT = 480
FPS = 30

# 摄像头类型选择
# 'default' - 使用系统默认摄像头（通过OpenCV）
# 'realsense' - 使用Intel RealSense D435摄像头
CAMERA_TYPE = 'default'  # 默认使用普通摄像头，无需RealSense

# RealSense摄像头参数
REALSENSE_WIDTH = 424
REALSENSE_HEIGHT = 240
REALSENSE_FPS = 15
REALSENSE_ENABLE_DEPTH = False  # 是否启用深度数据（D435的优势）

# 眼部行为分析参数
# 根据 Porter & Ten Brinke (2008) 的研究
EYE_BLINK_THRESHOLD = {
    'normal_min': 10,  # 正常眨眼频率：10-20次/分钟
    'normal_max': 20,
    'suspicious_low': 5,  # 低于此值认为异常（认知负荷导致的抑制）
    'suspicious_high': 30  # 高于此值认为异常（压力释放后的爆发）
}

# 默认值
DEFAULT_BLINK_RATE = 15.0  # 默认眨眼频率（次/分钟）
DEFAULT_SPEECH_RATE = 150.0  # 默认语速（词/分钟）


# 眼动追踪参数
# 基于 Mann et al. (2002) 关于视线方向与认知的研究
GAZE_DIRECTION_THRESHOLD = {
    'left_up_duration': 0.5,  # 持续时间超过0.5秒认为有意义
    'right_up_duration': 0.5,
    'abnormal_frequency': 5  # 每分钟超过5次认为异常
}

# 瞳孔直径变化
# 基于 Vrij (2008) 关于自主神经系统反应的研究
PUPIL_DILATION_THRESHOLD = {
    'change_rate': 0.15  # 瞳孔直径变化率超过15%认为异常
}

# 面部表情参数
# 基于 Ekman & Friesen (1978) 的面部动作编码系统（FACS）
FACIAL_AU_WEIGHTS = {
    'AU4': 0.8,   # 眉毛皱起（紧张）
    'AU12': 0.6,  # 嘴角上扬（需区分真假笑）
    'AU14': 0.9,  # 嘴角收紧（压力）
    'AU15': 0.7,  # 嘴角下拉（负面情绪）
    'AU23': 0.8,  # 嘴唇紧抿（抑制）
}

# 微表情阈值
# 基于 Ekman (2003) 关于微表情持续时间的研究
MICRO_EXPRESSION_DURATION = {
    'min': 0.04,  # 微表情最短持续时间：40ms
    'max': 0.5    # 微表情最长持续时间：500ms
}

# 头部运动参数
HEAD_MOVEMENT_THRESHOLD = {
    'shake_frequency': 3,  # 每分钟摇头次数超过3次认为异常
    'nod_frequency': 5,    # 每分钟点头次数超过5次认为异常
}

# 语音分析参数
# 基于 Vrij (2008) 和 DePaulo et al. (2003) 的研究
AUDIO_PARAMETERS = {
    'sample_rate': 16000,
    'chunk_size': 1024,
    'pitch_change_threshold': 50,  # 基频变化超过50Hz认为异常
    'speech_rate_normal': (120, 160),  # 正常语速：120-160词/分钟
    'pause_duration_threshold': 2.0,  # 停顿超过2秒认为异常
}

# 综合研判权重
# 多模态融合权重分配
JUDGMENT_WEIGHTS = {
    'eye_behavior': 0.30,      # 眼部行为权重30%
    'facial_expression': 0.35, # 面部表情权重35%
    'head_movement': 0.15,     # 头部运动权重15%
    'audio_features': 0.20     # 语音特征权重20%
}

# 可信度评分阈值
CREDIBILITY_THRESHOLDS = {
    'honest': 0.7,              # 大于0.7认为诚实
    'suspicious': 0.4,          # 0.4-0.7之间认为疑似撒谎
    'highly_suspicious': 0.0    # 小于0.4认为高度疑似撒谎
}

# 数据缓冲区大小（用于实时图表）
BUFFER_SIZE = 300  # 保存最近300帧的数据（约10秒）

# GUI参数
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
CHART_UPDATE_INTERVAL = 100  # 图表更新间隔（毫秒）

# 健康风险监测参数
# 抑郁症风险阈值
DEPRESSION_BLINK_RATE_THRESHOLD_LOW = 8.0  # 眨眼频率过低阈值
DEPRESSION_GAZE_AVOIDANCE_THRESHOLD = 0.3  # 凝视回避阈值
DEPRESSION_AU4_THRESHOLD = 0.3  # AU4（眉头紧锁）阈值
DEPRESSION_AU15_THRESHOLD = 0.2  # AU15（嘴角下拉）阈值
DEPRESSION_AU23_THRESHOLD = 0.2  # AU23（嘴唇紧抿）阈值
DEPRESSION_SPEECH_RATE_THRESHOLD_LOW = 100.0  # 语速过慢阈值
DEPRESSION_PITCH_VARIABILITY_THRESHOLD_LOW = 0.1  # 音调变化平坦阈值
DEPRESSION_POSTURE_CHANGE_THRESHOLD_LOW = 0.1  # 姿势变化少阈值
DEPRESSION_ARM_ACTIVITY_THRESHOLD_LOW = 0.1  # 手臂活动减少阈值

# 猝死风险阈值
SUDDEN_DEATH_PUPIL_CHANGE_THRESHOLD_HIGH = 0.3  # 瞳孔变化率过高阈值
SUDDEN_DEATH_AU4_THRESHOLD = 0.4  # AU4持续高强度阈值
SUDDEN_DEATH_PITCH_VARIABILITY_THRESHOLD_LOW = 0.05  # 音调变化平坦阈值
SUDDEN_DEATH_SHOULDER_TENSION_THRESHOLD_HIGH = 0.3  # 肩部紧张度高阈值
SUDDEN_DEATH_ARM_ACTIVITY_THRESHOLD_LOW = 0.05  # 手臂活动低下阈值
SUDDEN_DEATH_POSTURE_CHANGE_THRESHOLD_LOW = 0.05  # 姿势变化低下阈值
