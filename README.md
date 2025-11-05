# 违规行为检测识别系统

基于 Ultralytics YOLO 的违规行为检测识别系统，专门用于检测吸烟和不戴头盔行为，并实时显示检测画面。

## 功能特点

- ✅ **吸烟行为检测**：实时检测画面中的吸烟行为
- ✅ **头盔佩戴检测**：检测未佩戴安全头盔的人员
- ✅ **实时画面显示**：显示带有检测框和标签的实时视频流
- ✅ **智能目标跟踪**：避免对同一目标重复发出警报
- ✅ **自动截图保存**：自动保存违规行为截图到历史记录
- ✅ **警报日志记录**：将所有警报信息保存到 JSON 日志文件
- ✅ **中文界面支持**：完整的中文标签和提示信息
- ✅ **GPU 加速支持**：支持 CUDA GPU 加速，提升检测速度

## 系统要求

### 硬件要求
- **CPU**: Intel i5 或更高（推荐 i7 以上）
- **内存**: 8GB RAM 以上（推荐 16GB）
- **GPU**: NVIDIA GPU（可选，用于加速，推荐 GTX 1060 或更高）
- **摄像头**: USB 摄像头或内置摄像头

### 软件要求
- **操作系统**: Windows 10/11 (64位)
- **Python**: 3.8 - 3.11
- **CUDA**: 11.8 或更高（如果使用 GPU 加速）

## 安装步骤

### 1. 安装 Python

从 [Python 官网](https://www.python.org/downloads/) 下载并安装 Python 3.8-3.11。

**重要**: 安装时勾选 "Add Python to PATH"。

### 2. 安装 CUDA（可选，用于 GPU 加速）

如果你有 NVIDIA GPU，建议安装 CUDA：

1. 访问 [NVIDIA CUDA 下载页面](https://developer.nvidia.com/cuda-downloads)
2. 下载并安装 CUDA Toolkit 11.8 或更高版本
3. 安装对应版本的 cuDNN

### 3. 克隆或下载项目

```bash
# 如果使用 Git
git clone <repository-url>
cd helmet_smoking_detect

# 或直接下载并解压项目文件
```

### 4. 创建虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
venv\Scripts\activate

# 如果激活成功，命令行前面会显示 (venv)
```

### 5. 安装依赖包

```bash
# 升级 pip
python -m pip install --upgrade pip

# 安装项目依赖
pip install -r requirements.txt
```

**注意**: 如果安装过程中遇到网络问题，可以使用国内镜像源：

```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 6. 准备 YOLO 模型文件

创建 `models` 文件夹并放置训练好的模型：

```
helmet_smoking_detect/
├── models/
│   ├── smoking_best.pt      # 吸烟检测模型
│   └── helmet_best.pt        # 头盔检测模型
├── violation_detection_system.py
├── requirements.txt
└── README.md
```

**模型获取方式**：
- 使用自己训练的 YOLOv8 模型
- 或从项目提供的模型库下载
- 或使用 Ultralytics 提供的预训练模型进行微调

## 使用方法

### 基本使用

使用默认摄像头和默认参数：

```bash
python violation_detection_system.py
```

### 高级参数配置

```bash
python violation_detection_system.py \
    --source 0 \
    --smoking-model models/smoking_best.pt \
    --helmet-model models/helmet_best.pt \
    --smoking-conf 0.5 \
    --helmet-conf 0.5 \
    --target-timeout 20.0
```

### 参数说明

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--source` | str | `0` | 相机源（0=默认相机，或视频文件路径） |
| `--smoking-model` | str | `models/smoking_best.pt` | 吸烟检测模型路径 |
| `--helmet-model` | str | `models/helmet_best.pt` | 头盔检测模型路径 |
| `--smoking-conf` | float | `0.5` | 吸烟检测置信度阈值 (0.0-1.0) |
| `--helmet-conf` | float | `0.5` | 头盔检测置信度阈值 (0.0-1.0) |
| `--target-timeout` | float | `20.0` | 目标消失超时时间（秒） |
| `--no-display` | flag | False | 禁用实时画面显示 |

### 使用示例

#### 1. 使用视频文件作为输入

```bash
python violation_detection_system.py --source test_video.mp4
```

#### 2. 调整检测灵敏度

降低置信度阈值可以检测更多目标，但可能增加误报：

```bash
python violation_detection_system.py --smoking-conf 0.3 --helmet-conf 0.3
```

提高置信度阈值可以减少误报，但可能漏检：

```bash
python violation_detection_system.py --smoking-conf 0.7 --helmet-conf 0.7
```

#### 3. 使用外部 USB 摄像头

```bash
# Windows 通常从 0 开始编号
python violation_detection_system.py --source 1
```

#### 4. 无界面模式（后台运行）

```bash
python violation_detection_system.py --no-display
```

## 输出文件说明

### 1. 违规截图

保存位置：`violation_history/` 文件夹

文件命名格式：`{违规类型}_{时间戳}.jpg`

示例：
- `smoking_20240104_143025.jpg`
- `no_helmet_20240104_143126.jpg`

**注意**: 同一类型的违规行为每 60 秒最多保存一张截图，避免重复。

### 2. 警报日志

保存位置：`violation_alerts.json`

格式：JSON 数组，包含所有警报记录

示例内容：
```json
[
  {
    "type": "smoking",
    "confidence": 0.85,
    "timestamp": "2024-01-04 14:30:25",
    "description": "检测到吸烟行为 (置信度: 0.85)",
    "image_path": "violation_history/smoking_20240104_143025.jpg"
  },
  {
    "type": "no_helmet",
    "confidence": 0.92,
    "timestamp": "2024-01-04 14:31:26",
    "description": "检测到未戴头盔 (置信度: 0.92)",
    "image_path": "violation_history/no_helmet_20240104_143126.jpg"
  }
]
```

## 界面说明

### 实时显示窗口

窗口标题：`Violation Detection System - Live Feed`

显示信息：
- **Frame**: 当前帧数
- **FPS**: 实时帧率
- **Time**: 当前时间
- **Violations**: 当前帧检测到的违规数量
- **Tracked**: 正在跟踪的目标数量

### 检测框颜色

- 🔴 **红色框**: 吸烟行为
- 🟠 **橙色框**: 未戴头盔

### 退出系统

按键盘 `Q` 键退出系统。

## 常见问题

### 1. 无法打开摄像头

**问题**: 提示 "无法打开相机源"

**解决方案**:
- 检查摄像头是否被其他程序占用
- 尝试更改 `--source` 参数（0, 1, 2...）
- 确认摄像头驱动已正确安装

### 2. 检测速度慢

**问题**: FPS 很低，画面卡顿

**解决方案**:
- 安装 CUDA 并使用 GPU 加速
- 降低输入视频分辨率
- 使用更小的 YOLO 模型（如 YOLOv8n）

### 3. 检测不准确

**问题**: 误报或漏检

**解决方案**:
- 调整置信度阈值 `--smoking-conf` 和 `--helmet-conf`
- 使用更多数据重新训练模型
- 确保光照条件良好

### 4. 中文显示乱码

**问题**: 标签显示为方块或乱码

**解决方案**:
- 确保 Windows 系统已安装中文字体
- 检查 `C:/Windows/Fonts/` 目录下是否有 `msyh.ttc`（微软雅黑）

### 5. CUDA 相关错误

**问题**: 提示 CUDA 错误或无法使用 GPU

**解决方案**:
```bash
# 检查 PyTorch CUDA 是否正确安装
python -c "import torch; print(torch.cuda.is_available())"

# 如果返回 False，重新安装 PyTorch
pip uninstall torch torchvision
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
```

## 模型训练指南

### 准备数据集

1. 收集吸烟和头盔相关图像
2. 使用标注工具（如 LabelImg、Roboflow）标注数据
3. 按 YOLO 格式组织数据集：

```
dataset/
├── images/
│   ├── train/
│   └── val/
└── labels/
    ├── train/
    └── val/
```

### 训练模型

```python
from ultralytics import YOLO

# 加载预训练模型
model = YOLO('yolov8n.pt')

# 训练模型
model.train(
    data='dataset.yaml',
    epochs=100,
    imgsz=640,
    batch=16,
    name='smoking_detection'
)
```

### 导出模型

```python
# 导出为 .pt 格式
model.export(format='torchscript')
```

## 性能优化建议

### 1. 硬件优化
- 使用 NVIDIA GPU 进行加速
- 增加系统内存
- 使用 SSD 存储

### 2. 软件优化
- 使用较小的 YOLO 模型（YOLOv8n, YOLOv8s）
- 降低输入分辨率
- 调整批处理大小

### 3. 参数调优
- 根据实际场景调整置信度阈值
- 调整目标跟踪超时时间
- 优化截图保存间隔

## 技术架构

### 核心组件

1. **ViolationDetectionSystem**: 主检测系统类
   - 相机初始化和管理
   - 模型加载和推理
   - 画面显示和标注

2. **ViolationTargetTracker**: 目标跟踪器
   - 避免重复警报
   - 目标生命周期管理
   - 自动清理消失目标

3. **检测模型**: YOLO 目标检测
   - 吸烟行为检测
   - 头盔佩戴检测

### 工作流程

```
相机输入 → 帧读取 → YOLO检测 → 结果过滤 → 
目标跟踪 → 警报判断 → 截图保存 → 日志记录 → 画面显示
```

## 与参考代码的对比

本系统基于 ROS2 版本的异常检测系统改造，主要差异：

| 特性 | ROS2 版本 | Windows 版本 |
|------|-----------|--------------|
| 运行环境 | Linux + ROS2 | Windows 独立运行 |
| 通信方式 | ROS2 Topic | 本地文件/日志 |
| 检测类型 | 火焰/烟雾/人脸/车牌 | 吸烟/头盔 |
| 图像输入 | ROS2 Image Topic | OpenCV VideoCapture |
| 依赖项 | ROS2 + cv_bridge | 纯 Python |

## 许可证

本项目仅供学习和研究使用。

## 技术支持

如有问题，请通过以下方式联系：
- 提交 Issue
- 发送邮件

## 更新日志

### v1.0.0 (2024-01-04)
- ✅ 初始版本发布
- ✅ 支持吸烟和头盔检测
- ✅ 实时画面显示
- ✅ 智能目标跟踪
- ✅ 自动截图和日志记录
