#!/usr/bin/env python3
"""
GPU 环境检查脚本
用于诊断 CUDA 和 GPU 配置问题
"""

import sys

print("=" * 60)
print("GPU 环境诊断工具")
print("=" * 60)
print()

# 1. 检查 Python 版本
print("1. Python 版本:")
print(f"   {sys.version}")
print()

# 2. 检查 PyTorch
try:
    import torch
    print("2. PyTorch 信息:")
    print(f"   版本: {torch.__version__}")
    print(f"   CUDA 是否可用: {torch.cuda.is_available()}")
    
    if torch.cuda.is_available():
        print(f"   CUDA 版本: {torch.version.cuda}")
        print(f"   cuDNN 版本: {torch.backends.cudnn.version()}")
        print(f"   GPU 设备数量: {torch.cuda.device_count()}")
        
        for i in range(torch.cuda.device_count()):
            print(f"   GPU {i}: {torch.cuda.get_device_name(i)}")
            props = torch.cuda.get_device_properties(i)
            print(f"      - 显存: {props.total_memory / 1024**3:.2f} GB")
            print(f"      - 计算能力: {props.major}.{props.minor}")
    else:
        print("   ⚠️  CUDA 不可用")
        print()
        print("   可能的原因:")
        print("   1. 未安装 NVIDIA GPU 驱动")
        print("   2. 未安装 CUDA Toolkit")
        print("   3. PyTorch 安装的是 CPU 版本")
        print("   4. CUDA 版本与 PyTorch 不匹配")
    print()
    
except ImportError as e:
    print("2. PyTorch 未安装")
    print(f"   错误: {e}")
    print()

# 3. 检查 NVIDIA 驱动
print("3. NVIDIA 驱动检查:")
try:
    import subprocess
    result = subprocess.run(['nvidia-smi'], capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        print("   ✅ NVIDIA 驱动已安装")
        print()
        print("   nvidia-smi 输出:")
        print("-" * 60)
        print(result.stdout)
        print("-" * 60)
    else:
        print("   ❌ nvidia-smi 命令执行失败")
        print("   可能未安装 NVIDIA 驱动")
except FileNotFoundError:
    print("   ❌ 未找到 nvidia-smi 命令")
    print("   请安装 NVIDIA GPU 驱动")
except Exception as e:
    print(f"   ❌ 检查失败: {e}")
print()

# 4. 检查 Ultralytics
try:
    from ultralytics import YOLO
    print("4. Ultralytics YOLO:")
    print("   ✅ 已安装")
    
    # 测试 YOLO 模型加载
    try:
        import torch
        if torch.cuda.is_available():
            print("   测试 GPU 推理...")
            # 创建一个小的测试模型
            model = YOLO('yolov8n.pt')  # 会自动下载
            device = torch.device('cuda:0')
            model.to(device)
            print(f"   ✅ 模型已加载到 GPU: {device}")
        else:
            print("   ⚠️  CUDA 不可用，无法测试 GPU 推理")
    except Exception as e:
        print(f"   ⚠️  GPU 测试失败: {e}")
    print()
    
except ImportError:
    print("4. Ultralytics YOLO:")
    print("   ❌ 未安装")
    print()

# 5. 环境变量检查
print("5. 环境变量:")
import os
cuda_path = os.environ.get('CUDA_PATH', '未设置')
cuda_home = os.environ.get('CUDA_HOME', '未设置')
print(f"   CUDA_PATH: {cuda_path}")
print(f"   CUDA_HOME: {cuda_home}")
print()

# 6. 总结和建议
print("=" * 60)
print("诊断总结:")
print("=" * 60)

try:
    import torch
    if torch.cuda.is_available():
        print("✅ 您的系统支持 GPU 加速")
        print("   系统应该可以正常使用 GPU 进行检测")
        print()
        print("如果仍然显示使用 CPU，请检查:")
        print("1. 确保运行的是正确的 Python 环境（虚拟环境）")
        print("2. 重新启动程序")
        print("3. 检查是否有其他程序占用 GPU")
    else:
        print("❌ 您的系统不支持 GPU 加速")
        print()
        print("解决方案:")
        print()
        print("方案 1: 安装 CUDA 支持的 PyTorch")
        print("-" * 60)
        print("1. 访问 https://pytorch.org/get-started/locally/")
        print("2. 选择您的配置（Windows, Pip, Python, CUDA 11.8）")
        print("3. 运行安装命令，例如:")
        print()
        print("   pip uninstall torch torchvision")
        print("   pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118")
        print()
        print("方案 2: 安装 CUDA Toolkit")
        print("-" * 60)
        print("1. 检查您的 NVIDIA GPU 型号")
        print("2. 访问 https://developer.nvidia.com/cuda-downloads")
        print("3. 下载并安装 CUDA Toolkit 11.8 或更高版本")
        print("4. 重新安装 PyTorch（使用方案 1 的命令）")
        print()
        print("方案 3: 更新 NVIDIA 驱动")
        print("-" * 60)
        print("1. 访问 https://www.nvidia.com/Download/index.aspx")
        print("2. 下载最新的 GPU 驱动")
        print("3. 安装后重启电脑")
        print("4. 重新安装 PyTorch（使用方案 1 的命令）")
        
except ImportError:
    print("❌ PyTorch 未安装")
    print()
    print("请先安装 PyTorch:")
    print("pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118")

print()
print("=" * 60)
print("检查完成")
print("=" * 60)
