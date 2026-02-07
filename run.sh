#!/bin/bash

# 多资产监控Agent系统启动脚本

echo "======================================"
echo "🚀 Multi-Asset Monitoring Agent"
echo "======================================"

# 检查Python版本
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# 创建虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "📚 Installing dependencies..."
pip install -r requirements.txt -q

# 初始化项目
echo "⚙️ Initializing project..."
python setup.py

# 启动系统
echo ""
echo "======================================"
echo "选择运行模式:"
echo "1. 后台监控系统 (main.py)"
echo "2. Web Dashboard (dashboard.py)"
echo "3. 退出"
echo "======================================"
read -p "请输入选择 (1-3): " choice

case $choice in
    1)
        echo "🚀 Starting monitoring agent..."
        python main.py
        ;;
    2)
        echo "🎨 Starting dashboard..."
        streamlit run dashboard.py
        ;;
    3)
        echo "👋 Exiting..."
        exit 0
        ;;
    *)
        echo "❌ Invalid choice"
        exit 1
        ;;
esac