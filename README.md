# 🚀 多资产实时监控Agent系统

一个全功能的AI驱动投资组合监控系统，集成了多资产行情采集、智能波动预警、组合优化建议和Web可视化仪表盘。

## ⚡ 快速演示

```bash
# 1. 克隆项目
git clone https://github.com/yourusername/multi-asset-monitoring-agent.git
cd multi-asset-monitoring-agent

# 2. 运行初始化
python setup.py

# 3. 编辑配置
nano config/config.yaml

# 4. 启动系统
bash run.sh  # Linux/Mac
# 或
run.bat     # Windows
```

## ✨ 核心功能

### 📊 多资产实时监控
- **股票市场**：美股、A股、港股、欧股、日股、巴西股（yfinance + TuShare）
- **大宗商品**：黄金、白银、原油、天然气期货
- **加密资产**：比特币、以太坊等（Binance API）
- **债券市场**：美国国债收益率等
- **市场状态**：全球开盘/休市实时检查

### 🚨 智能波动预警
- **多维度检测**：
  - 历史波动率异常（超均值N倍）
  - 单次价格波幅异常（日内跳空）
  - 趋势反转信号（均线穿越）
- **预警渠道**：Telegram、邮件、企业微信、钉钉
- **智能去重**：防止同资产短时间内重复预警
- **预警等级**：critical、high、medium、low

### 🎯 投资组合优化
三种优化算法，可根据风险偏好选择：
- **最大夏普比率**：在给定风险下收益最高
- **最小方差**：风险最低的组合
- **风险平价**：各资产风险贡献均衡

### 📈 Web Dashboard（Streamlit）
- **实时行情页**：多资产K线、相关性热力图
- **预警日志页**：历史预警分析、预警分布统计
- **组合优化页**：三种策略对比、权重可视化
- **回测分析页**：历史表现、月度统计、夏普比率
- **系统监控页**：Agent运行日志、API连接状态

### 💾 数据持久化
- SQLite数据库存储行情、预警、优化结果
- CSV导出支持
- 完整的历史追溯
- 支持扩展为时间序列数据库（InfluxDB）

## 🛠️ 技术架构

### Agent组件
```
MarketDataAgent          → 数据采集 (yfinance、CCXT、API)
  ↓
VolatilityDetectionAgent → 波动检测 (统计分析)
  ↓
PortfolioOptimizerAgent  → 组合优化 (凸优化、MPT)
  ↓
NotificationAgent        → 多渠道推送
  ↓
DatabaseManager          → 数据持久化
```

### 框架和库
- **Agent编排**：LangGraph、CrewAI
- **数据处理**：Pandas、NumPy、SciPy
- **优化算法**：cvxpy、scikit-learn
- **仪表盘**：Streamlit、Plotly
- **通知**：Telegram Bot API、SMTP、Webhook
- **任务调度**：schedule、APScheduler

## 📦 安装

### 前置要求
- Python 3.9+
- pip 或 conda

### 步骤1：克隆和环境配置

```bash
# 克隆项目
git clone https://github.com/yourusername/multi-asset-monitoring-agent.git
cd multi-asset-monitoring-agent

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

# 升级pip
pip install --upgrade pip
```

### 步骤2：安装依赖

```bash
pip install -r requirements.txt
```

### 步骤3：初始化项目

```bash
python setup.py
```

这会自动创建必要的目录和配置文件。

### 步骤4：配置系统

编辑 `config/config.yaml`：

```yaml
# Telegram通知
notifications:
  telegram:
    enabled: true
    token: "YOUR_BOT_TOKEN"      # 从 @BotFather 获取
    chat_id: "YOUR_CHAT_ID"       # 你的聊天ID

# 监控资产
assets:
  stocks:
    - symbol: "AAPL"
      weight: 0.15
  crypto:
    - symbol: "BTC/USDT"
      weight: 0.15

# 波动率检测
volatility:
  volatility_multiplier: 2.0      # 2倍历史均值触发预警
  spike_threshold: 0.03           # 3%单次波幅触发预警
```

## 🚀 使用指南

### 方式1：后台监控系统

```bash
python main.py
```

系统会：
1. 每5分钟自动获取行情数据
2. 实时计算波动率和检测异常
3. 在发现异常时推送预警通知
4. 每天00:00执行组合优化
5. 所有数据保存到数据库

### 方式2：Web仪表盘

```bash
streamlit run dashboard.py
```

打开浏览器访问 `http://localhost:8501`，可以看到：
- **实时行情**：全球主要资产的价格和走势
- **预警日志**：历史预警记录和统计分析
- **组合优化**：三种优化策略的对比
- **回测分析**：策略的历史表现
- **系统监控**：各Agent的运行状态

### 方式3：Docker部署

```bash
# 构建镜像
docker build -t multi-asset-agent .

# 运行容器
docker run -p 8501:8501 -v $(pwd)/data:/app/data multi-asset-agent

# 或使用Docker Compose
docker-compose up -d
```

## 📊 实际例子

### 场景1：监控黄金波动

```python
from agents.market_data_agent import MarketDataAgent
from agents.volatility_detection_agent import VolatilityDetectionAgent
import asyncio

async def monitor_gold():
    market_agent = MarketDataAgent()
    volatility_agent = VolatilityDetectionAgent()
    
    # 获取黄金数据
    gold_data = await market_agent.fetch_stock_data('GC=F', period='3mo')
    
    # 检测波动
    alerts = volatility_agent.analyze_asset_volatility('Gold', gold_data)
    
    for alert in alerts:
        print(f"🚨 {alert.asset}: {alert.recommendation}")

asyncio.run(monitor_gold())
```

### 场景2：获取组合优化建议

```python
from agents.portfolio_optimizer_agent import PortfolioOptimizerAgent
import yfinance as yf
import pandas as pd

# 获取数据
symbols = ['AAPL', 'MSFT', 'GOOGL', 'GC=F', 'BTC=F']
data = {s: yf.download(s, period='1y', progress=False)['Close'] for s in symbols}

# 优化
optimizer = PortfolioOptimizerAgent()
returns = optimizer.calculate_returns(data)

# 三种方案
max_sharpe = optimizer.optimize_max_sharpe(returns)
print(f"最大夏普比率: {max_sharpe.sharpe_ratio:.2f}")
print(f"资产权重: {max_sharpe.asset_weights}")

min_var = optimizer.optimize_min_variance(returns)
print(f"最小方差: {min_var.expected_volatility:.2%}")

risk_parity = optimizer.optimize_risk_parity(returns)
print(f"风险平价: 标准差均衡配置")
```

### 场景3：自定义预警规则

编辑 `config/config.yaml` 中的 `volatility` 部分：

```yaml
volatility:
  volatility_window: 30        # 用30天历史计算波动率
  volatility_multiplier: 3.0   # 超过历史均值3倍预警
  spike_threshold: 0.05        # 5%单次波幅预警
  alert_cooldown: 600          # 同资产预警间隔10分钟
  atr_period: 20               # ATR计算周期
```

## 🔧 高级配置

### 添加新的数据源

修改 `agents/market_data_agent.py`：

```python
self.custom_sources = {
    'ApiName': {
        'url': 'https://api.example.com',
        'auth_token': 'YOUR_TOKEN',
        'update_interval': 60
    }
}
```

### 自定义优化算法

在 `agents/portfolio_optimizer_agent.py` 中添加：

```python
def optimize_custom(self, returns_df):
    # 你的优化逻辑
    pass
```

### 集成自定义通知渠道

创建 `notifications/custom_notifier.py`：

```python
from notifications import NotificationBase

class CustomNotifier(NotificationBase):
    async def send(self, title, message, details=None):
        # 实现你的通知逻辑
        pass
```

## 📈 性能指标

系统的性能表现：
- **数据采集**：<2秒（10个资产）
- **波动检测**：<1秒
- **组合优化**：<5秒（4个资产）
- **通知推送**：<3秒
- **内存占用**：~200MB
- **CPU占用**：<5%（空闲状态）

## 📝 日志记录

日志文件保存在 `logs/system.log`，包含：
- Agent启动/停止事件
- 数据获取结果
- 检测到的预警
- 优化结果
- 错误堆栈跟踪

查看实时日志：
```bash
tail -f logs/system.log
```

## 🧪 测试

运行单元测试：
```bash
python -m pytest tests/ -v
```

覆盖范围：
- 市场数据采集
- 波���率计算
- 组合优化算法
- 数据库操作

## 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork项目
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开Pull Request

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🆘 故障排除

### 问题1：Telegram消息不发送
- 检查Token是否正确
- 确认Chat ID正确
- 检查网络连接

### 问题2：数据获取失败
- 验证API限流（yfinance每分钟60调用）
- 检查网络连接
- 查看日志文件中的错误

### 问题3：Dashboard不显示
- 确保Streamlit已安装
- 检查端口8501是否被占用
- 尝试 `streamlit run dashboard.py --server.port 8502`

## 📞 联系方式

- 📧 Email: your_email@example.com
- 💬 Telegram: @yourhandle
- 🐛 Issues: GitHub Issues

## 🙏 致谢

感谢以下开源项目：
- LangChain / LangGraph
- Streamlit
- yfinance
- CCXT
- Plotly

---

**最后更新**: 2024-01-15
**版本**: 1.0.0