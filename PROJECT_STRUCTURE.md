# 项目结构说明

本文档说明违规行为检测识别系统的项目结构和各文件的作用。

## 目录结构

```
helmet_smoking_detect/
├── violation_detection_system.py    # 主程序文件
├── requirements.txt                 # Python 依赖包列表
├── config.yaml                      # 配置文件
├── README.md                        # 项目说明文档
├── USAGE_EXAMPLES.md               # 使用示例文档
├── TROUBLESHOOTING.md              # 故障排查指南
├── PROJECT_STRUCTURE.md            # 本文件
├── setup.bat                       # 安装脚本（Windows）
├── quick_start.bat                 # 快速启动脚本（Windows）
├── models/                         # 模型文件夹
│   ├── smoking_best.pt            # 吸烟检测模型（需自行放置）
│   └── helmet_best.pt             # 头盔检测模型（需自行放置）
├── violation_history/              # 违规截图保存文件夹（自动创建）
├── violation_alerts.json           # 警报日志文件（自动生成）
├── venv/                           # Python 虚拟环境（运行 setup.bat 后创建）
└── detect_node/                    # 参考代码文件夹
    └── anomaly_detection_publisher.py  # ROS2 版本参考代码
```

## 核心文件说明

### 1. violation_detection_system.py

**主程序文件**，包含所有检测逻辑。

**主要类**：
- `ViolationDetectionSystem`: 主检测系统类
  - 相机初始化和管理
  - 模型加载和推理
  - 画面显示和标注
  - 警报发布和日志记录

- `ViolationTargetTracker`: 目标跟踪器类
  - 避免重复警报
  - 目标生命周期管理
  - 自动清理消失目标

**主要功能**：
- 实时视频流处理
- YOLO 模型推理
- 中文文本绘制
- 截图保存
- JSON 日志记录

### 2. requirements.txt

**Python 依赖包列表**。

包含的主要依赖：
- `torch`: PyTorch 深度学习框架
- `ultralytics`: YOLO 目标检测库
- `opencv-python`: 计算机视觉库
- `Pillow`: 图像处理库
- `numpy`: 数值计算库

### 3. config.yaml

**系统配置文件**（可选使用）。

包含的配置项：
- 相机设置（分辨率、帧率）
- 模型路径
- 置信度阈值
- 目标跟踪参数
- 警报冷却时间
- 截图设置
- 显示设置
- 颜色和字体配置

**注意**：当前版本通过命令行参数配置，此文件供参考。

### 4. README.md

**项目主文档**，包含：
- 功能特点
- 系统要求
- 安装步骤
- 使用方法
- 参数说明
- 常见问题
- 技术架构

### 5. USAGE_EXAMPLES.md

**详细使用示例**，包含：
- 基础使用示例
- 高级配置示例
- 视频文件处理
- 批量处理
- 性能调优
- 常见场景配置

### 6. TROUBLESHOOTING.md

**故障排查指南**，包含：
- 安装问题解决
- 运行时问题解决
- 检测问题优化
- 性能优化建议
- 调试技巧

### 7. setup.bat

**Windows 安装脚本**。

功能：
1. 检查 Python 安装
2. 创建虚拟环境
3. 安装依赖包
4. 创建必要文件夹
5. 检查 CUDA 支持

使用方法：
```bash
# 双击运行或在命令行执行
setup.bat
```

### 8. quick_start.bat

**快速启动脚本**。

功能：
1. 激活虚拟环境
2. 检查模型文件
3. 启动检测系统

使用方法：
```bash
# 双击运行或在命令行执行
quick_start.bat
```

## 自动生成的文件和文件夹

### violation_history/

**违规截图保存文件夹**。

- 自动创建
- 存储违规行为截图
- 文件命名格式：`{类型}_{时间戳}.jpg`
- 建议定期清理

### violation_alerts.json

**警报日志文件**。

格式：JSON 数组
内容：
- 违规类型
- 置信度
- 时间戳
- 描述信息
- 截图路径

示例：
```json
[
  {
    "type": "smoking",
    "confidence": 0.85,
    "timestamp": "2024-01-04 14:30:25",
    "description": "检测到吸烟行为 (置信度: 0.85)",
    "image_path": "violation_history/smoking_20240104_143025.jpg"
  }
]
```

### venv/

**Python 虚拟环境文件夹**。

- 运行 `setup.bat` 后创建
- 包含所有 Python 依赖包
- 隔离项目环境，避免冲突

## 模型文件

### models/smoking_best.pt

**吸烟检测模型**（需自行准备）。

要求：
- YOLOv8 格式（.pt 文件）
- 训练用于检测吸烟行为
- 推荐使用 YOLOv8n 或 YOLOv8s 以获得更好的速度

### models/helmet_best.pt

**头盔检测模型**（需自行准备）。

要求：
- YOLOv8 格式（.pt 文件）
- 训练用于检测未戴头盔
- 类别应包含 "no_helmet" 或类似标签

## 参考代码

### detect_node/anomaly_detection_publisher.py

**ROS2 版本的参考代码**。

用途：
- 提供实现参考
- 展示完整功能
- 帮助理解系统架构

主要差异：
- ROS2 环境 vs Windows 独立环境
- Topic 通信 vs 本地文件
- 多种检测类型 vs 专注吸烟和头盔

## 数据流程

```
1. 相机/视频输入
   ↓
2. 读取帧
   ↓
3. YOLO 模型推理
   ├─ 吸烟检测模型
   └─ 头盔检测模型
   ↓
4. 结果处理
   ├─ 置信度过滤
   └─ 边界框提取
   ↓
5. 目标跟踪
   ├─ 生成目标 ID
   ├─ 检查重复
   └─ 清理过期目标
   ↓
6. 警报判断
   ├─ 冷却时间检查
   └─ 发布新警报
   ↓
7. 输出
   ├─ 保存截图
   ├─ 记录日志
   └─ 显示画面
```

## 配置优先级

系统配置的优先级（从高到低）：

1. **命令行参数**
   ```bash
   python violation_detection_system.py --smoking-conf 0.6
   ```

2. **代码中的默认值**
   ```python
   parser.add_argument('--smoking-conf', type=float, default=0.5)
   ```

3. **config.yaml**（当前版本未实现，供参考）

## 扩展建议

### 添加新的检测类型

1. 准备新的 YOLO 模型
2. 在 `init_detection_models()` 中加载模型
3. 在 `detect_violations()` 中添加检测逻辑
4. 在 `draw_detections()` 中添加绘制逻辑
5. 更新颜色配置

### 添加数据库支持

替换 JSON 日志为数据库：
```python
import sqlite3
# 创建数据库连接
# 保存警报到数据库
```

### 添加 Web 界面

使用 Flask 或 FastAPI：
```python
from flask import Flask, render_template
# 创建 Web 服务
# 实时推送检测结果
```

### 添加邮件通知

```python
import smtplib
# 发送警报邮件
```

## 维护建议

### 日常维护

1. **每天**：
   - 检查系统运行状态
   - 查看警报日志

2. **每周**：
   - 清理历史截图
   - 检查磁盘空间
   - 验证检测准确性

3. **每月**：
   - 更新依赖包
   - 备份重要数据
   - 性能评估

### 备份策略

重要文件备份：
- 模型文件（`models/`）
- 配置文件（`config.yaml`）
- 警报日志（`violation_alerts.json`）
- 重要截图（`violation_history/`）

### 版本控制

建议使用 Git 进行版本控制：

```bash
# 初始化 Git 仓库
git init

# 添加 .gitignore
echo "venv/" >> .gitignore
echo "violation_history/" >> .gitignore
echo "*.pyc" >> .gitignore
echo "__pycache__/" >> .gitignore

# 提交代码
git add .
git commit -m "Initial commit"
```

## 性能基准

### 硬件配置参考

| 配置 | CPU | GPU | 预期 FPS |
|------|-----|-----|----------|
| 低配 | i5-8400 | 无 | 5-10 |
| 中配 | i7-9700 | GTX 1060 | 20-30 |
| 高配 | i9-10900 | RTX 3060 | 40-60 |

### 模型性能对比

| 模型 | 大小 | 速度 | 准确性 |
|------|------|------|--------|
| YOLOv8n | 6MB | 最快 | 中等 |
| YOLOv8s | 22MB | 快 | 良好 |
| YOLOv8m | 52MB | 中等 | 很好 |
| YOLOv8l | 87MB | 慢 | 优秀 |

## 许可和使用

本项目基于参考代码改造，用于学习和研究目的。

使用限制：
- 仅供学习和研究
- 商业使用需获得授权
- 遵守相关法律法规

## 联系和支持

遇到问题时：
1. 查看 `TROUBLESHOOTING.md`
2. 查看 `USAGE_EXAMPLES.md`
3. 提交 Issue
4. 联系技术支持

## 更新记录

### v1.0.0 (2024-01-04)
- ✅ 初始版本
- ✅ 基础检测功能
- ✅ 目标跟踪
- ✅ 警报系统
- ✅ 完整文档

---

**最后更新**: 2024-01-04
**文档版本**: 1.0.0
