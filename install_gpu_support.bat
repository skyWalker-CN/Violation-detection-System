@echo off
REM GPU 支持安装脚本 - 自动安装 CUDA 版本的 PyTorch

echo ========================================
echo GPU 支持安装向导
echo ========================================
echo.

REM 检查虚拟环境
if not exist "venv\" (
    echo [错误] 未找到虚拟环境
    echo 请先运行 setup.bat
    pause
    exit /b 1
)

REM 激活虚拟环境
echo [信息] 激活虚拟环境...
call venv\Scripts\activate.bat
echo.

REM 检查 NVIDIA 驱动
echo [信息] 检查 NVIDIA 驱动...
nvidia-smi >nul 2>&1
if errorlevel 1 (
    echo [警告] 未检测到 NVIDIA GPU 或驱动未安装
    echo.
    echo 请先安装 NVIDIA 驱动:
    echo 1. 访问 https://www.nvidia.com/Download/index.aspx
    echo 2. 下载并安装最新驱动
    echo 3. 重启电脑后再运行此脚本
    echo.
    pause
    exit /b 1
)

echo [成功] 检测到 NVIDIA GPU
nvidia-smi
echo.

REM 询问用户选择 CUDA 版本
echo 请选择要安装的 CUDA 版本:
echo.
echo 1. CUDA 11.8 (推荐，兼容性好)
echo 2. CUDA 12.1 (最新版本)
echo 3. CPU 版本 (不使用 GPU)
echo.
set /p choice="请输入选项 (1/2/3): "

if "%choice%"=="1" (
    set "cuda_version=cu118"
    set "cuda_name=CUDA 11.8"
) else if "%choice%"=="2" (
    set "cuda_version=cu121"
    set "cuda_name=CUDA 12.1"
) else if "%choice%"=="3" (
    set "cuda_version=cpu"
    set "cuda_name=CPU"
) else (
    echo [错误] 无效的选项
    pause
    exit /b 1
)

echo.
echo [信息] 您选择了: %cuda_name%
echo.

REM 卸载现有的 PyTorch
echo [信息] 卸载现有的 PyTorch...
pip uninstall torch torchvision torchaudio -y
echo.

REM 安装新版本
echo [信息] 安装 PyTorch (%cuda_name%)...
echo [提示] 这可能需要几分钟，请耐心等待...
echo.

if "%cuda_version%"=="cpu" (
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
) else (
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/%cuda_version%
)

if errorlevel 1 (
    echo.
    echo [错误] 安装失败
    echo.
    echo 尝试使用国内镜像源...
    if "%cuda_version%"=="cpu" (
        pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu -i https://pypi.tuna.tsinghua.edu.cn/simple
    ) else (
        pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/%cuda_version% -i https://pypi.tuna.tsinghua.edu.cn/simple
    )
)

echo.
echo [信息] 验证安装...
python -c "import torch; print('PyTorch 版本:', torch.__version__); print('CUDA 可用:', torch.cuda.is_available()); print('GPU:', torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'None')"

echo.
echo ========================================
echo 安装完成！
echo ========================================
echo.

if "%cuda_version%"=="cpu" (
    echo 您已安装 CPU 版本的 PyTorch
    echo 系统将使用 CPU 进行检测
) else (
    echo 请运行以下命令验证 GPU 配置:
    echo python check_gpu.py
    echo.
    echo 然后启动检测系统:
    echo python violation_detection_system.py
)

echo.
pause
