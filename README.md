# "AI心鉴"心理情绪感知与陈述可信度研判系统

## 项目简介

这是一个基于计算机视觉、语音处理和机器学习技术的桌面应用程序，能够通过电脑摄像头和麦克风实时分析被测者的多模态生理与行为特征，辅助研判其心理情绪状态和陈述可信度。

**重要声明**：本系统所有分析指标均有已发表的学术论文作为理论支撑。根据 Bond & DePaulo (2006) 的研究，人类测谎的准确率仅略高于随机猜测（约54%）。因此，本系统应仅作为辅助工具，不应作为唯一或绝对的判断依据。

## 核心功能

### 1. 眼部行为分析（左侧面板）

- **眨眼频率监测**：实时绘制每秒眨眼次数曲线
  - 学术依据：Porter & Ten Brinke (2008) - 认知负荷增加导致眨眼模式改变
  
- **瞳孔直径变化**：估算瞳孔扩张情况（普通摄像头为估算值）
  - 学术依据：Vrij (2008) - 自主神经系统反应与压力相关
  
- **凝视方向分析**：追踪视线偏移方向和频率
  - 学术依据：Mann et al. (2002) - 视线方向与认知活动的关联

### 2. 面部表情分析（右侧面板）

- **嘴部微表情**：监测嘴唇紧抿、嘴角收紧等微表情强度
  - 学术依据：Ekman (2003) - 微表情持续时间和情绪抑制
  
- **面部动作单元 (AU)**：基于 FACS 系统识别特定面部肌肉运动
  - AU4：眉头紧锁（紧张）
  - AU12：嘴角上扬（微笑，需区分真假）
  - AU14：嘴角收紧（压力）
  - AU15：嘴角下拉（负面情绪）
  - AU23：嘴唇紧抿（抑制）
  - 学术依据：Ekman & Friesen (1978) - 面部动作编码系统（FACS）
  
- **头部运动**：点头和摇头频率分析
  - 学术依据：Vrij (2008) - 头部运动与撒谎陈述的相关性

### 3. 语音特征分析（右侧面板）

- **基频（音调）变化**：监测声音音高的异常变化
  - 学术依据：DePaulo et al. (2003) - 撒谎时音调升高
  
- **语速变化**：分析说话速度的波动
  
- **停顿分析**：统计无声段的频率和时长
  - 学术依据：Vrij (2008) - 撒谎者需要时间构思，导致更多停顿

### 4. 综合研判模型

- **多模态融合**：整合眼部、面部、语音特征的加权评分
  - 眼部行为：30%
  - 面部表情：35%
  - 头部运动：15%
  - 语音特征：20%
  
- **实时可信度评分**：0-1 之间的连续评分
  - \> 0.7：诚实
  - 0.4-0.7：疑似撒谎
  - < 0.4：高度疑似撒谎
  
- **置信度评估**：根据数据质量和一致性给出判断置信度

## 技术架构

### 技术栈

- **编程语言**：Python 3.8+
- **GUI 框架**：PyQt5
- **计算机视觉**：OpenCV
- **面部识别**：MediaPipe Face Mesh (468个面部标记点)
- **语音分析**：Librosa + PyAudio
- **数据可视化**：Matplotlib
- **数值计算**：NumPy, SciPy

### 模块架构

```
liar/
├── main.py                  # 主程序入口
├── config.py                # 配置参数和阈值
├── gui.py                   # PyQt5 GUI 界面
├── video_processor.py       # 视频流处理和 MediaPipe 集成
├── eye_analyzer.py          # 眼部行为分析
├── facial_analyzer.py       # 面部表情和头部运动分析
├── audio_analyzer.py        # 语音特征分析
├── judgment_model.py        # 综合研判模型
├── visualization.py         # 实时图表绘制
├── requirements.txt         # 依赖包列表
└── README.md               # 本文档
```

## 安装与使用

### 环境要求

- Python 3.8 或更高版本
- 摄像头（用于面部识别）
- 麦克风（用于语音分析）
- Windows / macOS / Linux

### 安装步骤

1. **克隆或下载项目**

```bash
cd liar
```

2. **安装依赖包**

```bash
pip install -r requirements.txt
```

**注意**：
- Windows 用户安装 PyAudio 可能遇到问题，建议使用预编译版本：
  ```bash
  pip install pipwin
  pipwin install pyaudio
  ```
- macOS 用户可能需要先安装 portaudio：
  ```bash
  brew install portaudio
  pip install pyaudio
  ```

3. **运行程序**

```bash
python main.py
```

或者直接运行 GUI：

```bash
python gui.py
```

### 使用说明

1. **启动系统**：运行 `main.py` 后会显示欢迎界面和使用提示
2. **准备测试环境**：
   - 确保光线充足
   - 被测者正面对摄像头，距离适中（约50-80cm）
   - 麦克风正常工作
3. **开始分析**：点击"开始分析"按钮
4. **观察指标**：
   - 左侧面板显示眼部行为数据
   - 右侧面板显示面部表情和语音数据
   - 中央显示实时视频和综合评分图表
   - 底部状态栏显示最终研判结论
5. **停止分析**：点击"停止分析"按钮
6. **重置系统**：点击"重置"按钮清空所有数据

## 学术参考文献

1. **Ekman, P., & Friesen, W. V. (1978).** *Facial Action Coding System: A technique for the measurement of facial movement.* Palo Alto: Consulting Psychologists Press.
   - FACS 系统的奠基性工作

2. **Ekman, P. (2003).** *Emotions Revealed: Recognizing Faces and Feelings to Improve Communication and Emotional Life.* Times Books.
   - 微表情理论

3. **Porter, S., & Ten Brinke, L. (2008).** *Reading between the lies: Identifying concealed and falsified emotions in universal facial expressions.* Psychological Science, 19(5), 508-514.
   - 眨眼模式与认知负荷

4. **Mann, S., Vrij, A., & Bull, R. (2002).** *Suspects, lies, and videotape: An analysis of authentic high-stake liars.* Law and Human Behavior, 26(3), 365-376.
   - 视线方向与认知活动（注意：此理论存在争议）

5. **Vrij, A. (2008).** *Detecting lies and deceit: Pitfalls and opportunities.* John Wiley & Sons.
   - 测谎综合理论和方法

6. **DePaulo, B. M., Lindsay, J. J., Malone, B. E., Muhlenbruck, L., Charlton, K., & Cooper, H. (2003).** *Cues to deception.* Psychological Bulletin, 129(1), 74-118.
   - 欺骗线索的元分析

7. **Bond, C. F., & DePaulo, B. M. (2006).** *Accuracy of deception judgments.* Personality and Social Psychology Review, 10(3), 214-234.
   - 测谎准确率研究

8. **Soukupová, T., & Čech, J. (2016).** *Real-Time Eye Blink Detection using Facial Landmarks.* 21st Computer Vision Winter Workshop.
   - 眼睛纵横比（EAR）方法

## 系统限制与注意事项

1. **准确性限制**：
   - 系统不能替代专业的测谎仪（多导生理记录仪）
   - 准确率受环境、个体差异等多种因素影响
   - 某些指标（如瞳孔直径）使用普通摄像头时精度有限

2. **环境要求**：
   - 需要稳定的光线条件
   - 避免强逆光或侧光
   - 减少背景干扰

3. **个体差异**：
   - 不同人的基线行为模式差异很大
   - 紧张、疾病、药物等因素会影响结果
   - 需要足够的观察时间建立基线（建议至少1分钟）

4. **伦理考虑**：
   - 使用本系统应遵守相关法律法规
   - 尊重被测者的隐私和尊严
   - 不应用于非法或不道德的目的

## 开发与贡献

本项目采用模块化设计，便于扩展和改进。欢迎提出建议或贡献代码。

### 未来改进方向

1. 集成更精确的眼动追踪设备
2. 添加更多的语音特征（如声纹分析）
3. 使用深度学习模型提升AU检测精度
4. 增加心率变异性（HRV）分析（需额外硬件）
5. 支持多被测者同时分析
6. 添加数据导出和报告生成功能

## 许可证

本项目仅供学术研究和教育用途。

## 联系方式

如有问题或建议，请通过项目仓库提交 Issue。

---

**再次强调**：本系统仅供辅助参考，不应作为唯一或绝对的判断依据。在任何正式场合使用前，请咨询法律和伦理专家的意见。
