@echo off
REM 违规行为检测识别系统 - 安装脚本

echo ========================================
echo 违规行为检测识别系统 - 安装向导
echo ========================================
echo.

REM 检查 Python 是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未检测到 Python
    echo 请先从 https://www.python.org/downloads/ 安装 Python 3.8-3.11
    pause
    exit /b 1
)

echo [信息] 检测到 Python:
python --version
echo.

REM 创建虚拟环境
if exist "venv\" (
    echo [信息] 虚拟环境已存在，跳过创建
) else (
    echo [信息] 创建虚拟环境...
    python -m venv venv
    if errorlevel 1 (
        echo [错误] 虚拟环境创建失败
        pause
        exit /b 1
    )
    echo [成功] 虚拟环境创建完成
)
echo.

REM 激活虚拟环境
echo [信息] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 升级 pip
echo [信息] 升级 pip...
python -m pip install --upgrade pip
echo.

REM 安装依赖
echo [信息] 安装项目依赖...
echo [提示] 这可能需要几分钟时间，请耐心等待...
echo.

pip install -r requirements.txt

if errorlevel 1 (
    echo.
    echo [错误] 依赖安装失败
    echo [提示] 如果网络问题，可以尝试使用国内镜像源:
    echo pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
    pause
    exit /b 1
)

echo.
echo [成功] 依赖安装完成
echo.

REM 创建必要的文件夹
echo [信息] 创建必要的文件夹...
if not exist "models\" mkdir models
if not exist "violation_history\" mkdir violation_history
echo [成功] 文件夹创建完成
echo.

REM 检查 CUDA
echo [信息] 检查 CUDA 支持...
python -c "import torch; print('CUDA 可用:', torch.cuda.is_available()); print('CUDA 版本:', torch.version.cuda if torch.cuda.is_available() else '未安装')"
echo.

REM 退出虚拟环境
deactivate

echo ========================================
echo 安装完成！
echo ========================================
echo.
echo 下一步操作:
echo 1. 将训练好的模型文件放入 models 文件夹:
echo    - models\smoking_best.pt  (吸烟检测模型)
echo    - models\helmet_best.pt   (头盔检测模型)
echo.
echo 2. 运行 quick_start.bat 启动系统
echo    或使用命令: python violation_detection_system.py
echo.
pause
