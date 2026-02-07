@echo off
REM 多资产监控Agent系统启动脚本 (Windows)

echo ======================================
echo 🚀 Multi-Asset Monitoring Agent
echo ======================================

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python not installed
    exit /b 1
)

REM 创建虚拟环境
if not exist "venv" (
    echo 📦 Creating virtual environment...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 安装依赖
echo 📚 Installing dependencies...
pip install -r requirements.txt -q

REM 初始化项目
echo ⚙️ Initializing project...
python setup.py

REM 启动系统
echo.
echo ======================================
echo 选择运行模式:
echo 1. 后台监控系统 (main.py)
echo 2. Web Dashboard (dashboard.py)
echo 3. 退出
echo ======================================

set /p choice="请输入选择 (1-3): "

if "%choice%"=="1" (
    echo 🚀 Starting monitoring agent...
    python main.py
) else if "%choice%"=="2" (
    echo 🎨 Starting dashboard...
    streamlit run dashboard.py
) else if "%choice%"=="3" (
    echo 👋 Exiting...
    exit /b 0
) else (
    echo ❌ Invalid choice
    exit /b 1
)