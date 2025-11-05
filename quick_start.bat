@echo off
REM 违规行为检测识别系统 - 快速启动脚本

echo ========================================
echo 违规行为检测识别系统
echo ========================================
echo.

REM 检查虚拟环境是否存在
if not exist "venv\" (
    echo [错误] 未找到虚拟环境
    echo 请先运行 setup.bat 进行初始化
    pause
    exit /b 1
)

REM 激活虚拟环境
echo [信息] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查模型文件
if not exist "models\smoking_best.pt" (
    echo [警告] 未找到吸烟检测模型: models\smoking_best.pt
)

if not exist "models\helmet_best.pt" (
    echo [警告] 未找到头盔检测模型: models\helmet_best.pt
)

echo.
echo [信息] 启动检测系统...
echo [提示] 按 Ctrl+C 或在窗口中按 'q' 键退出
echo.

REM 运行检测系统
python violation_detection_system.py

REM 退出虚拟环境
deactivate

echo.
echo [信息] 系统已退出
pause
