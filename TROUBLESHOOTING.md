# AI撒谎研判系统故障排除指南

如果您在运行AI撒谎研判系统时遇到问题，请按照以下步骤进行故障排除。

## 基本测试

1. **测试Python安装**
   - 双击运行 `test_python.bat`
   - 这将测试您的Python安装是否正常工作
   - 如果测试成功，您将看到"测试成功！Python工作正常"的消息

2. **测试最简GUI应用**
   - 双击运行 `run_minimal_app.bat`
   - 这将测试PyQt5是否正常工作
   - 如果测试成功，您将看到一个简单的窗口

## 常见问题

### 1. Python未安装或未添加到PATH

**症状**：运行批处理文件时出现"'python'不是内部或外部命令"的错误。

**解决方案**：
- 确保已安装Python 3.10
- 安装时勾选"Add Python to PATH"选项
- 或者手动将Python添加到PATH环境变量

### 2. PyQt5安装问题

**症状**：运行时出现"No module named 'PyQt5'"的错误。

**解决方案**：
- 手动安装PyQt5：打开命令提示符，运行 `pip install PyQt5`
- 如果上述方法不起作用，尝试：`python -m pip install PyQt5`

### 3. mediapipe安装问题

**症状**：运行时出现"No module named 'mediapipe'"的错误。

**解决方案**：
- mediapipe仅支持Python 3.7-3.10版本
- 确保使用兼容的Python版本
- 手动安装mediapipe：`pip install mediapipe`

### 4. OpenCV安装问题

**症状**：运行时出现"No module named 'cv2'"的错误。

**解决方案**：
- 手动安装OpenCV：`pip install opencv-python`

### 5. 权限问题

**症状**：运行批处理文件时出现权限错误。

**解决方案**：
- 右键点击批处理文件，选择"以管理员身份运行"

## 手动运行应用程序

如果批处理文件无法工作，您可以尝试直接从命令行运行应用程序：

1. 打开命令提示符（按Win+R，输入cmd，按回车）
2. 导航到项目目录：`cd 路径\到\liar文件夹`
3. 安装依赖：`pip install PyQt5 pyqtgraph opencv-python`
4. 运行简化版应用：`python simple_desktop_app.py`

## 使用替代Python版本

如果您有多个Python版本，可以尝试指定版本运行：

```
py -3.10 simple_desktop_app.py
```

或者使用完整路径：

```
C:\Python310\python.exe simple_desktop_app.py
```

## 联系支持

如果您尝试了上述所有方法仍然无法解决问题，请提供以下信息：

1. 操作系统版本
2. Python版本（`python --version`的输出）
3. 错误消息的完整文本
4. 您尝试运行的批处理文件名称
