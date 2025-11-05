# GPU 加速配置指南

本指南帮助您配置 NVIDIA GPU 加速，大幅提升检测速度。

## 🎯 为什么需要 GPU 加速？

| 配置 | 预期 FPS | 检测延迟 |
|------|----------|----------|
| CPU (i7) | 5-10 | 100-200ms |
| GPU (GTX 1060) | 20-30 | 30-50ms |
| GPU (RTX 3060) | 40-60 | 15-25ms |

**GPU 加速可以提升 3-10 倍的检测速度！**

## 📋 前提条件

1. **NVIDIA GPU**
   - 支持 CUDA 的 NVIDIA 显卡
   - 推荐：GTX 1060 或更高
   - 查看支持列表：https://developer.nvidia.com/cuda-gpus

2. **Windows 10/11 (64位)**

3. **足够的显存**
   - 最低：4GB
   - 推荐：6GB 或更高

## 🔍 第一步：检查当前状态

运行 GPU 诊断脚本：

```bash
python check_gpu.py
```

这将显示：
- PyTorch 版本和 CUDA 支持情况
- GPU 驱动状态
- 详细的诊断信息

## 🚀 第二步：安装 NVIDIA 驱动

### 方法 1: 自动检测安装（推荐）

1. 访问 [NVIDIA 驱动下载页面](https://www.nvidia.com/Download/index.aspx)
2. 点击 "自动检测您的 GPU"
3. 下载并安装最新驱动
4. **重启电脑**

### 方法 2: 手动选择安装

1. 访问 [NVIDIA 驱动下载页面](https://www.nvidia.com/Download/index.aspx)
2. 选择您的 GPU 型号
3. 下载对应的驱动程序
4. 安装并**重启电脑**

### 验证驱动安装

打开命令行，运行：

```bash
nvidia-smi
```

如果显示 GPU 信息，说明驱动安装成功。

## 🔧 第三步：安装 CUDA Toolkit

### 推荐版本：CUDA 11.8

1. 访问 [CUDA Toolkit 下载页面](https://developer.nvidia.com/cuda-11-8-0-download-archive)

2. 选择：
   - Operating System: Windows
   - Architecture: x86_64
   - Version: 10 或 11
   - Installer Type: exe (local)

3. 下载并运行安装程序（约 3GB）

4. 安装选项：
   - ✅ CUDA Toolkit
   - ✅ CUDA Samples
   - ✅ CUDA Documentation
   - ⚠️  如果已安装驱动，可以取消勾选 Driver components

5. 等待安装完成（约 10-15 分钟）

### 验证 CUDA 安装

```bash
nvcc --version
```

应该显示 CUDA 版本信息。

## 🐍 第四步：安装 CUDA 版本的 PyTorch

### 重要：卸载现有的 PyTorch

```bash
# 激活虚拟环境
venv\Scripts\activate

# 卸载现有版本
pip uninstall torch torchvision torchaudio -y
```

### 安装 CUDA 11.8 版本的 PyTorch

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

**注意**：这个下载可能需要几分钟，文件较大（约 2-3GB）。

### 如果网络较慢，使用国内镜像

```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 其他 CUDA 版本

如果您的系统使用不同的 CUDA 版本：

**CUDA 12.1**:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

**CUDA 11.7**:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu117
```

**仅 CPU 版本**（如果不需要 GPU）:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

## ✅ 第五步：验证 GPU 配置

### 运行完整检查

```bash
python check_gpu.py
```

应该看到：
```
✅ 您的系统支持 GPU 加速
   系统应该可以正常使用 GPU 进行检测
```

### 快速验证

```bash
python -c "import torch; print('CUDA 可用:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None')"
```

预期输出：
```
CUDA 可用: True
GPU: NVIDIA GeForce GTX 1060
```

## 🎮 第六步：运行检测系统

现在重新启动检测系统：

```bash
python violation_detection_system.py
```

您应该看到：
```
📊 GPU 环境检查:
   PyTorch 版本: 2.x.x+cu118
   CUDA 是否可用: True
   CUDA 版本: 11.8
   GPU 设备数量: 1
   GPU 0: NVIDIA GeForce GTX 1060
      显存: 6.00 GB

✅ 使用 GPU 加速: NVIDIA GeForce GTX 1060
```

## 🔥 性能对比

### 测试场景：1280x720 视频流

| 配置 | FPS | CPU 占用 | GPU 占用 |
|------|-----|----------|----------|
| CPU only (i7-9700) | 8 | 85% | - |
| GPU (GTX 1060) | 28 | 25% | 60% |
| GPU (RTX 3060) | 55 | 15% | 45% |

## ❓ 常见问题

### 问题 1: 显示 "CUDA 不可用"

**可能原因**：
1. NVIDIA 驱动未安装或版本过旧
2. CUDA Toolkit 未安装
3. PyTorch 安装的是 CPU 版本
4. CUDA 版本与 PyTorch 不匹配

**解决方案**：
```bash
# 1. 检查驱动
nvidia-smi

# 2. 检查 CUDA
nvcc --version

# 3. 重新安装 PyTorch
pip uninstall torch torchvision -y
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# 4. 验证
python check_gpu.py
```

### 问题 2: 显示 "CUDA out of memory"

**解决方案**：

1. **降低输入分辨率**：
   修改代码中的相机设置：
   ```python
   self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
   self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
   ```

2. **使用更小的模型**：
   - YOLOv8n (最小，6MB)
   - YOLOv8s (小，22MB)

3. **关闭其他占用 GPU 的程序**

4. **清理 GPU 缓存**：
   ```python
   import torch
   torch.cuda.empty_cache()
   ```

### 问题 3: 安装 PyTorch 时下载很慢

**解决方案**：

使用清华大学镜像源：
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

或使用阿里云镜像：
```bash
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118 -i https://mirrors.aliyun.com/pypi/simple/
```

### 问题 4: 多个 GPU，如何选择特定的 GPU？

**方法 1：环境变量**
```bash
set CUDA_VISIBLE_DEVICES=0
python violation_detection_system.py
```

**方法 2：修改代码**
在 `init_detection_models()` 中：
```python
device = torch.device("cuda:1")  # 使用第二个 GPU
```

### 问题 5: GPU 占用率很低

**可能原因**：
- 输入分辨率太低
- 模型太小
- CPU 成为瓶颈（图像预处理）

**优化建议**：
1. 增加输入分辨率
2. 使用更大的模型（YOLOv8m 或 YOLOv8l）
3. 使用批处理（如果处理视频文件）

## 📊 性能监控

### 实时监控 GPU 使用情况

在另一个命令行窗口运行：
```bash
nvidia-smi -l 1
```

这将每秒更新一次 GPU 状态，显示：
- GPU 使用率
- 显存使用情况
- 温度
- 功耗

### 在代码中监控

可以在代码中添加：
```python
if torch.cuda.is_available():
    print(f"GPU 显存使用: {torch.cuda.memory_allocated()/1024**2:.2f} MB")
    print(f"GPU 显存缓存: {torch.cuda.memory_reserved()/1024**2:.2f} MB")
```

## 🎓 进阶优化

### 1. 使用 TensorRT 加速（高级）

TensorRT 可以进一步提升 2-3 倍速度：

```bash
pip install nvidia-tensorrt
```

导出 TensorRT 模型：
```python
from ultralytics import YOLO
model = YOLO('smoking_best.pt')
model.export(format='engine')  # 导出为 TensorRT
```

### 2. 使用混合精度（FP16）

修改推理代码：
```python
results = self.models['smoking'](frame, conf=0.5, half=True)  # 使用 FP16
```

### 3. 批处理推理

如果处理视频文件，可以使用批处理：
```python
# 收集多帧
frames = [frame1, frame2, frame3, frame4]
# 批量推理
results = model(frames)
```

## 📚 参考资源

- [PyTorch 官方安装指南](https://pytorch.org/get-started/locally/)
- [CUDA Toolkit 下载](https://developer.nvidia.com/cuda-downloads)
- [NVIDIA 驱动下载](https://www.nvidia.com/Download/index.aspx)
- [Ultralytics YOLO 文档](https://docs.ultralytics.com/)

## 💡 总结

完成以上步骤后，您的系统应该能够：
- ✅ 使用 GPU 加速检测
- ✅ 获得 3-10 倍的性能提升
- ✅ 降低 CPU 占用率
- ✅ 实现实时检测（30+ FPS）

如果仍有问题，请运行 `python check_gpu.py` 获取详细诊断信息。
