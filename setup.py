"""
项目初始化脚本
"""

import os
import sys
from pathlib import Path

def create_project_structure():
    """创建项目目录结构"""
    
    directories = [
        'agents',
        'notifications',
        'database',
        'config',
        'logs',
        'data',
        'tests'
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    # 创建__init__.py文件
    init_files = [
        'agents/__init__.py',
        'notifications/__init__.py',
        'database/__init__.py',
        'config/__init__.py',
        'tests/__init__.py'
    ]
    
    for init_file in init_files:
        Path(init_file).touch(exist_ok=True)
        print(f"✅ Created: {init_file}")

def check_dependencies():
    """检查依赖"""
    
    required = {
        'pandas': 'pandas',
        'numpy': 'numpy',
        'streamlit': 'streamlit',
        'plotly': 'plotly',
        'yfinance': 'yfinance',
        'ccxt': 'ccxt',
        'pyyaml': 'yaml',
        'scipy': 'scipy',
        'sklearn': 'scikit-learn'
    }
    
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
            print(f"✅ {package} installed")
        except ImportError:
            missing.append(package)
            print(f"❌ {package} NOT installed")
    
    if missing:
        print(f"\n⚠️ Missing packages: {', '.join(missing)}")
        print(f"Run: pip install {' '.join(missing)}")
        return False
    
    return True

def create_config_template():
    """创建配置文件模板"""
    
    config_template = """# Multi-Asset Monitoring Agent System Configuration

# 数据库配置
database:
  path: "portfolio.db"

# 通知配置
notifications:
  telegram:
    enabled: false
    token: "YOUR_BOT_TOKEN"
    chat_id: "YOUR_CHAT_ID"
  email:
    enabled: false
    sender: "your_email@gmail.com"
    password: "your_password"

# 监控资产
assets:
  stocks:
    - symbol: "AAPL"
      weight: 0.15
  commodities:
    - symbol: "GC=F"
      weight: 0.15
  crypto:
    - symbol: "BTC/USDT"
      weight: 0.15

# 波动率检测
volatility:
  volatility_multiplier: 2.0
  spike_threshold: 0.03
"""
    
    config_path = 'config/config.yaml'
    if not os.path.exists(config_path):
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write(config_template)
        print(f"✅ Created config template: {config_path}")
    else:
        print(f"⚠️ Config already exists: {config_path}")

def main():
    """主初始化流程"""
    
    print("=" * 60)
    print("🚀 Initializing Multi-Asset Monitoring Agent System")
    print("=" * 60)
    
    print("\n📁 Creating project structure...")
    create_project_structure()
    
    print("\n📦 Checking dependencies...")
    deps_ok = check_dependencies()
    
    print("\n⚙️ Creating configuration files...")
    create_config_template()
    
    print("\n" + "=" * 60)
    if deps_ok:
        print("✅ Initialization completed successfully!")
        print("\nNext steps:")
        print("1. Edit config/config.yaml with your settings")
        print("2. Add Telegram bot token and chat ID")
        print("3. Run: python main.py")
        print("4. Or run dashboard: streamlit run dashboard.py")
    else:
        print("⚠️ Please install missing packages first")
        print("Then run this script again")
    print("=" * 60)

if __name__ == "__main__":
    main()