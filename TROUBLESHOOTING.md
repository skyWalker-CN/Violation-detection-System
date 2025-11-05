# 故障排查指南

本文档提供常见问题的解决方案。

## 安装问题

### 问题 1: pip 安装依赖失败

**错误信息**：
```
ERROR: Could not find a version that satisfies the requirement torch>=2.0.0
```

**解决方案**：

1. 确认 Python 版本（需要 3.8-3.11）：
```bash
python --version
```

2. 升级 pip：
```bash
python -m pip install --upgrade pip
```

3. 使用国内镜像源：
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 问题 2: PyTorch 安装失败

**解决方案**：

访问 [PyTorch 官网](https://pytorch.org/get-started/locally/) 获取适合你系统的安装命令。

**Windows + CUDA 11.8**：
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

**Windows + CPU only**：
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
```

### 问题 3: 虚拟环境激活失败

**错误信息**：
```
无法加载文件 venv\Scripts\Activate.ps1，因为在此系统上禁止运行脚本
```

**解决方案**：

以管理员身份运行 PowerShell，执行：
```powershell
Set-ExecutionPolicy RemoteSigned
```

或直接使用 CMD 而不是 PowerShell。

## 运行时问题

### 问题 4: 无法打开摄像头

**错误信息**：
```
❌ 无法打开相机源: 0
```

**解决方案**：

1. 检查摄像头是否被其他程序占用（如 Skype、Teams）
2. 尝试不同的摄像头编号：
```bash
python violation_detection_system.py --source 1
python violation_detection_system.py --source 2
```

3. 在设备管理器中检查摄像头驱动

4. 测试摄像头是否工作：
```python
import cv2
cap = cv2.VideoCapture(0)
print("摄像头是否打开:", cap.isOpened())
cap.release()
```

### 问题 5: 模型文件未找到

**错误信息**：
```
❌ 吸烟检测模型文件未找到: models/smoking_best.pt
```

**解决方案**：

1. 确认模型文件存在：
```bash
dir models
```

2. 检查文件名是否正确（区分大小写）

3. 使用绝对路径：
```bash
python violation_detection_system.py --smoking-model "C:/path/to/model.pt"
```

### 问题 6: CUDA 内存不足

**错误信息**：
```
RuntimeError: CUDA out of memory
```

**解决方案**：

1. 使用更小的模型（YOLOv8n 而不是 YOLOv8x）

2. 降低输入分辨率

3. 关闭其他占用 GPU 的程序

4. 使用 CPU 模式：
```python
# 在代码中强制使用 CPU
device = torch.device("cpu")
```

### 问题 7: 检测速度很慢

**症状**：FPS 低于 5

**解决方案**：

1. **安装 CUDA 支持**：
```bash
# 检查 CUDA 是否可用
python -c "import torch; print(torch.cuda.is_available())"
```

2. **使用更小的模型**：
   - YOLOv8n (最快)
   - YOLOv8s (平衡)
   - YOLOv8m (准确)

3. **降低输入分辨率**：
修改代码中的相机设置：
```python
self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
```

4. **提高置信度阈值**：
```bash
python violation_detection_system.py --smoking-conf 0.7 --helmet-conf 0.7
```

### 问题 8: 中文显示乱码

**症状**：标签显示为方块或问号

**解决方案**：

1. 确认系统已安装中文字体

2. 检查字体文件路径：
```python
import os
print(os.path.exists("C:/Windows/Fonts/msyh.ttc"))
```

3. 手动指定字体路径：
修改 `violation_detection_system.py` 中的字体路径

### 问题 9: 画面卡顿或延迟

**解决方案**：

1. 降低相机分辨率
2. 减少检测频率（跳帧处理）
3. 使用 GPU 加速
4. 关闭不必要的后台程序

## 检测问题

### 问题 10: 误报率高

**症状**：检测到很多不存在的违规行为

**解决方案**：

1. **提高置信度阈值**：
```bash
python violation_detection_system.py --smoking-conf 0.7 --helmet-conf 0.7
```

2. **使用更好的训练数据重新训练模型**

3. **改善光照条件**

4. **调整摄像头角度和位置**

### 问题 11: 漏检率高

**症状**：明显的违规行为未被检测到

**解决方案**：

1. **降低置信度阈值**：
```bash
python violation_detection_system.py --smoking-conf 0.3 --helmet-conf 0.3
```

2. **改善光照条件**

3. **确保目标在画面中清晰可见**

4. **使用更大的模型**（YOLOv8m 或 YOLOv8l）

5. **使用更多样化的数据重新训练模型**

### 问题 12: 重复警报

**症状**：同一个违规行为收到多次警报

**解决方案**：

这是正常的，系统已经内置了目标跟踪和冷却机制。如果仍然出现重复：

1. **增加冷却时间**：
修改代码中的冷却时间：
```python
self.smoking_cooldown = 20.0  # 增加到 20 秒
self.helmet_cooldown = 20.0
```

2. **增加目标跟踪超时**：
```bash
python violation_detection_system.py --target-timeout 30.0
```

## 文件和日志问题

### 问题 13: 截图未保存

**解决方案**：

1. 检查文件夹权限：
```bash
mkdir violation_history
```

2. 检查磁盘空间

3. 查看控制台错误信息

### 问题 14: 日志文件过大

**解决方案**：

1. 定期清理日志文件：
```bash
del violation_alerts.json
```

2. 或重命名保存：
```bash
move violation_alerts.json violation_alerts_backup_20240104.json
```

### 问题 15: 无法写入文件

**错误信息**：
```
PermissionError: [Errno 13] Permission denied
```

**解决方案**：

1. 以管理员身份运行程序

2. 检查文件夹权限

3. 确保文件未被其他程序打开

## 网络摄像头问题

### 问题 16: RTSP 流连接失败

**错误信息**：
```
❌ 无法打开相机源: rtsp://...
```

**解决方案**：

1. 检查网络连接

2. 验证 RTSP URL 是否正确

3. 测试 RTSP 流：
```bash
ffplay rtsp://192.168.1.100:554/stream
```

4. 检查防火墙设置

5. 尝试使用 VLC 播放器测试流

### 问题 17: 网络延迟高

**解决方案**：

1. 使用有线网络而不是 WiFi

2. 降低视频流分辨率

3. 使用本地缓存

## 性能优化

### 问题 18: CPU 占用率 100%

**解决方案**：

1. 启用 GPU 加速

2. 降低检测频率（跳帧）

3. 使用更小的模型

4. 降低输入分辨率

### 问题 19: 内存占用过高

**解决方案**：

1. 定期清理历史截图

2. 限制日志文件大小

3. 减少缓存大小

4. 使用更小的模型

## 系统兼容性

### 问题 20: Windows 7 兼容性

**解决方案**：

Windows 7 可能不支持最新版本的 PyTorch。建议：

1. 升级到 Windows 10/11

2. 或使用较旧版本的依赖：
```bash
pip install torch==1.13.1 torchvision==0.14.1
```

### 问题 21: 32 位系统

**错误信息**：
```
ERROR: Could not find a version that satisfies the requirement torch
```

**解决方案**：

PyTorch 不支持 32 位系统，必须使用 64 位 Windows。

## 调试技巧

### 启用详细日志

在代码开头添加：
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 测试单个组件

创建测试脚本：

**测试摄像头**：
```python
import cv2
cap = cv2.VideoCapture(0)
ret, frame = cap.read()
if ret:
    cv2.imshow('Test', frame)
    cv2.waitKey(0)
cap.release()
```

**测试模型**：
```python
from ultralytics import YOLO
model = YOLO('models/smoking_best.pt')
results = model('test_image.jpg')
```

**测试 CUDA**：
```python
import torch
print("CUDA 可用:", torch.cuda.is_available())
print("CUDA 设备数:", torch.cuda.device_count())
if torch.cuda.is_available():
    print("当前设备:", torch.cuda.get_device_name(0))
```

## 获取帮助

如果以上方法都无法解决问题：

1. **查看详细错误信息**：
   - 完整的错误堆栈
   - 系统配置信息
   - Python 和依赖版本

2. **收集诊断信息**：
```bash
python --version
pip list
nvidia-smi  # 如果有 GPU
```

3. **提交 Issue**：
   - 详细描述问题
   - 提供错误信息
   - 说明已尝试的解决方案

## 预防性维护

### 定期检查

1. **每周**：
   - 清理历史截图
   - 检查日志文件大小
   - 验证模型性能

2. **每月**：
   - 更新依赖包
   - 备份重要数据
   - 检查系统性能

3. **每季度**：
   - 重新训练模型
   - 优化系统配置
   - 更新文档

### 系统健康检查脚本

创建 `health_check.py`：

```python
import os
import torch
import cv2
from ultralytics import YOLO

print("=== 系统健康检查 ===\n")

# 检查 Python 版本
import sys
print(f"Python 版本: {sys.version}")

# 检查 PyTorch
print(f"PyTorch 版本: {torch.__version__}")
print(f"CUDA 可用: {torch.cuda.is_available()}")

# 检查摄像头
cap = cv2.VideoCapture(0)
print(f"摄像头可用: {cap.isOpened()}")
cap.release()

# 检查模型文件
models = ['models/smoking_best.pt', 'models/helmet_best.pt']
for model_path in models:
    exists = os.path.exists(model_path)
    print(f"{model_path}: {'✅' if exists else '❌'}")

# 检查文件夹
folders = ['violation_history', 'models']
for folder in folders:
    exists = os.path.exists(folder)
    print(f"{folder}/: {'✅' if exists else '❌'}")

print("\n=== 检查完成 ===")
```

运行检查：
```bash
python health_check.py
```
