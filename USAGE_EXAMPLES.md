# 使用示例

本文档提供了违规行为检测识别系统的详细使用示例。

## 目录

1. [基础使用](#基础使用)
2. [高级配置](#高级配置)
3. [视频文件处理](#视频文件处理)
4. [批量处理](#批量处理)
5. [性能调优](#性能调优)
6. [常见场景](#常见场景)

## 基础使用

### 示例 1: 使用默认设置

最简单的使用方式，使用默认摄像头和默认参数：

```bash
python violation_detection_system.py
```

### 示例 2: 指定摄像头

如果有多个摄像头，可以指定使用哪一个：

```bash
# 使用第一个摄像头（默认）
python violation_detection_system.py --source 0

# 使用第二个摄像头
python violation_detection_system.py --source 1

# 使用第三个摄像头
python violation_detection_system.py --source 2
```

## 高级配置

### 示例 3: 自定义置信度阈值

根据实际需求调整检测灵敏度：

```bash
# 提高灵敏度（更容易检测，但可能增加误报）
python violation_detection_system.py --smoking-conf 0.3 --helmet-conf 0.3

# 降低灵敏度（减少误报，但可能漏检）
python violation_detection_system.py --smoking-conf 0.7 --helmet-conf 0.7

# 分别设置不同的阈值
python violation_detection_system.py --smoking-conf 0.6 --helmet-conf 0.4
```

### 示例 4: 指定模型路径

使用自定义路径的模型文件：

```bash
python violation_detection_system.py \
    --smoking-model "D:/models/my_smoking_model.pt" \
    --helmet-model "D:/models/my_helmet_model.pt"
```

### 示例 5: 调整目标跟踪参数

控制目标跟踪的超时时间：

```bash
# 短超时时间（5秒）- 更快清理消失的目标
python violation_detection_system.py --target-timeout 5.0

# 长超时时间（30秒）- 更长时间保持跟踪
python violation_detection_system.py --target-timeout 30.0
```

## 视频文件处理

### 示例 6: 处理视频文件

使用视频文件作为输入源：

```bash
# 处理单个视频文件
python violation_detection_system.py --source "test_video.mp4"

# 处理完整路径的视频
python violation_detection_system.py --source "D:/videos/surveillance_20240104.mp4"

# 处理 AVI 格式视频
python violation_detection_system.py --source "recording.avi"
```

### 示例 7: 处理网络摄像头流

使用 RTSP 或 HTTP 流：

```bash
# RTSP 流
python violation_detection_system.py --source "rtsp://192.168.1.100:554/stream"

# HTTP 流
python violation_detection_system.py --source "http://192.168.1.100:8080/video"
```

## 批量处理

### 示例 8: 批量处理多个视频

创建批处理脚本 `batch_process.bat`：

```batch
@echo off
echo 开始批量处理视频...

python violation_detection_system.py --source "video1.mp4" --no-display
python violation_detection_system.py --source "video2.mp4" --no-display
python violation_detection_system.py --source "video3.mp4" --no-display

echo 批量处理完成！
pause
```

### 示例 9: 后台运行（无界面）

在后台运行，不显示实时画面：

```bash
python violation_detection_system.py --no-display
```

## 性能调优

### 示例 10: 完整的性能优化配置

针对高性能需求的完整配置：

```bash
python violation_detection_system.py \
    --source 0 \
    --smoking-model "models/yolov8n_smoking.pt" \
    --helmet-model "models/yolov8n_helmet.pt" \
    --smoking-conf 0.6 \
    --helmet-conf 0.6 \
    --target-timeout 15.0
```

**说明**：
- 使用 YOLOv8n（nano）模型以提高速度
- 适中的置信度阈值平衡准确性和速度
- 合理的目标跟踪超时时间

### 示例 11: 低配置电脑优化

针对配置较低的电脑：

```bash
python violation_detection_system.py \
    --smoking-conf 0.7 \
    --helmet-conf 0.7 \
    --target-timeout 10.0
```

**优化建议**：
- 使用更小的模型（YOLOv8n）
- 提高置信度阈值减少计算量
- 降低输入分辨率

## 常见场景

### 示例 12: 工厂车间监控

监控工人是否佩戴安全头盔：

```bash
python violation_detection_system.py \
    --source 0 \
    --helmet-conf 0.5 \
    --smoking-conf 0.8 \
    --target-timeout 20.0
```

**说明**：
- 头盔检测使用较低阈值（更敏感）
- 吸烟检测使用较高阈值（减少误报）

### 示例 13: 办公区域监控

监控办公区域的吸烟行为：

```bash
python violation_detection_system.py \
    --source 1 \
    --smoking-conf 0.5 \
    --helmet-conf 0.9 \
    --target-timeout 30.0
```

**说明**：
- 吸烟检测使用较低阈值（更敏感）
- 头盔检测使用很高阈值（基本不检测）
- 较长的跟踪时间

### 示例 14: 建筑工地监控

同时监控吸烟和头盔：

```bash
python violation_detection_system.py \
    --source "rtsp://192.168.1.100:554/stream" \
    --smoking-conf 0.6 \
    --helmet-conf 0.5 \
    --target-timeout 25.0
```

### 示例 15: 录像回放分析

分析已录制的监控视频：

```bash
python violation_detection_system.py \
    --source "surveillance_20240104.mp4" \
    --smoking-conf 0.5 \
    --helmet-conf 0.5 \
    --no-display
```

**说明**：
- 使用 `--no-display` 加快处理速度
- 所有检测结果会保存到日志文件

## 组合使用

### 示例 16: 完整的生产环境配置

```bash
python violation_detection_system.py \
    --source "rtsp://camera.local/stream" \
    --smoking-model "models/smoking_v2.pt" \
    --helmet-model "models/helmet_v2.pt" \
    --smoking-conf 0.55 \
    --helmet-conf 0.50 \
    --target-timeout 20.0
```

### 示例 17: 测试和调试配置

```bash
python violation_detection_system.py \
    --source "test_video.mp4" \
    --smoking-conf 0.3 \
    --helmet-conf 0.3 \
    --target-timeout 5.0
```

**说明**：
- 使用测试视频
- 低置信度阈值以检测更多目标
- 短超时时间便于快速测试

## 输出文件查看

### 查看警报日志

```bash
# Windows 记事本
notepad violation_alerts.json

# 或使用任何文本编辑器
code violation_alerts.json
```

### 查看截图

```bash
# 打开截图文件夹
explorer violation_history
```

## Python 脚本调用

### 示例 18: 在 Python 脚本中使用

```python
import subprocess

# 基础调用
subprocess.run([
    "python", "violation_detection_system.py",
    "--source", "0"
])

# 带参数调用
subprocess.run([
    "python", "violation_detection_system.py",
    "--source", "test.mp4",
    "--smoking-conf", "0.5",
    "--helmet-conf", "0.5",
    "--no-display"
])
```

## 定时任务

### 示例 19: Windows 任务计划程序

创建 `run_detection.bat`：

```batch
@echo off
cd /d "C:\path\to\helmet_smoking_detect"
call venv\Scripts\activate.bat
python violation_detection_system.py --source 0 --no-display
deactivate
```

然后在 Windows 任务计划程序中设置定时运行。

## 故障排查

### 示例 20: 测试摄像头连接

```bash
# 测试默认摄像头
python violation_detection_system.py --source 0

# 如果失败，尝试其他编号
python violation_detection_system.py --source 1
python violation_detection_system.py --source 2
```

### 示例 21: 测试模型加载

创建测试脚本 `test_models.py`：

```python
from ultralytics import YOLO
import os

# 测试吸烟模型
if os.path.exists("models/smoking_best.pt"):
    print("加载吸烟检测模型...")
    model = YOLO("models/smoking_best.pt")
    print("✅ 吸烟模型加载成功")
else:
    print("❌ 未找到吸烟模型")

# 测试头盔模型
if os.path.exists("models/helmet_best.pt"):
    print("加载头盔检测模型...")
    model = YOLO("models/helmet_best.pt")
    print("✅ 头盔模型加载成功")
else:
    print("❌ 未找到头盔模型")
```

运行测试：

```bash
python test_models.py
```

## 总结

以上示例涵盖了系统的各种使用场景。根据实际需求选择合适的参数配置，可以获得最佳的检测效果。

**关键要点**：
- 根据场景调整置信度阈值
- 选择合适的模型大小平衡速度和准确性
- 使用目标跟踪避免重复警报
- 定期查看日志和截图文件
