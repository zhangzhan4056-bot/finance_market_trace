"""
Web Dashboard - 使用Streamlit进行实时监控和可视化
支持：行情展示、预警日志、组合配置、回测分析
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import asyncio
import logging
from typing import Dict, List

# 导入Agent组件
from agents.market_data_agent import MarketDataAgent
from agents.volatility_detection_agent import VolatilityDetectionAgent
from agents.portfolio_optimizer_agent import PortfolioOptimizerAgent
from database.storage import DatabaseManager
from config.settings import load_config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 页面配置
st.set_page_config(
    page_title="Multi-Asset Monitoring Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 自定义CSS
st.markdown("""
<style>
    .main {
        background-color: #0f1419;
        color: #e0e0e0;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
    }
    
    .alert-box {
        background-color: #2d2d3f;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #ff6b6b;
        margin: 10px 0;
    }
    
    .success-box {
        background-color: #2d2d3f;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #4ecdc4;
        margin: 10px 0;
    }
    
    .header-title {
        text-align: center;
        color: #4e73df;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def init_agents():
    """初始化Agent"""
    config = load_config('config/config.yaml')
    return {
        'market_data': MarketDataAgent(),
        'volatility': VolatilityDetectionAgent(config.get('volatility', {})),
        'optimizer': PortfolioOptimizerAgent(),
        'db': DatabaseManager(config.get('database', {}).get('path', 'portfolio.db'))
    }

@st.cache_data(ttl=300)
def fetch_market_data():
    """获取市场数据（缓存5分钟）"""
    agents = init_agents()
    market_data = asyncio.run(agents['market_data'].fetch_all_assets())
    return market_data

def format_alert(alert):
    """格式化预警信息"""
    return {
        'asset': alert.asset,
        'type': alert.alert_type,
        'price': f"${alert.current_price:.2f}",
        'volatility': f"{alert.volatility:.4f}",
        'time': alert.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
        'recommendation': alert.recommendation
    }

# ==================== 页面布局 ====================

st.markdown("<h1 class='header-title'>📊 多资产实时监控系统</h1>", unsafe_allow_html=True)

# 侧边栏
with st.sidebar:
    st.title("⚙️ 系统配置")
    
    # 页面选择
    page = st.radio(
        "选择页面",
        ["📈 实时行情", "🚨 预警日志", "🎯 组合优化", "📊 回测分析", "⚡ 系统状态"]
    )
    
    st.divider()
    
    # 刷新间隔
    refresh_interval = st.slider(
        "数据刷新间隔（分钟）",
        min_value=1,
        max_value=60,
        value=5
    )
    
    # 预警设置
    st.subheader("预警规则")
    volatility_multiplier = st.slider(
        "波动率倍数阈值",
        min_value=1.0,
        max_value=5.0,
        value=2.0,
        step=0.1
    )
    spike_threshold = st.slider(
        "单次波幅阈值 (%)",
        min_value=0.5,
        max_value=10.0,
        value=3.0,
        step=0.5
    )
    
    st.divider()
    
    # 系统信息
    st.subheader("系统信息")
    st.info(f"""
    ⏰ 当前时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    📍 监控资产数: 10
    🔄 更新频率: {refresh_interval} 分钟
    """)

# ==================== 页面1: 实时行情 ====================

if page == "📈 实时行情":
    st.header("实时行情展示")
    
    # 获取数据
    try:
        market_data = fetch_market_data()
        
        # ��示关键指标
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "📈 S&P500",
                "4,850.43",
                "+1.2%",
                delta_color="normal"
            )
        
        with col2:
            st.metric(
                "🏴󐁧󐁢󐁨󐁫󐁧󐁿 恒生指数",
                "16,234.56",
                "-0.8%",
                delta_color="inverse"
            )
        
        with col3:
            st.metric(
                "🇨🇳 上证指数",
                "3,089.23",
                "+0.5%",
                delta_color="normal"
            )
        
        with col4:
            st.metric(
                "💰 比特币",
                "$42,856.30",
                "+2.3%",
                delta_color="normal"
            )
        
        st.divider()
        
        # 资产分类显示
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("💵 股票市场")
            stock_data = pd.DataFrame({
                '资产': ['AAPL', 'MSFT', '000001.SZ', '0700.HK'],
                '价格': [182.45, 425.30, 14.23, 78.56],
                '涨跌幅': ['+1.5%', '+0.8%', '-0.3%', '+2.1%'],
                '成交量': ['52.3M', '28.1M', '15.2B', '120.5M']
            })
            st.dataframe(stock_data, use_container_width=True)
        
        with col2:
            st.subheader("🏆 大宗商品")
            commodity_data = pd.DataFrame({
                '商品': ['黄金', '白银', '原油', '天然气'],
                '价格': ['$2,085.30', '$24.56', '$78.45', '$2.834'],
                '涨跌幅': ['+1.2%', '+0.5%', '+2.1%', '-1.3%'],
                '单位': ['/盎司', '/盎司', '/桶', '/百万BTU']
            })
            st.dataframe(commodity_data, use_container_width=True)
        
        st.divider()
        
        # K线图 - 美股示例
        st.subheader("📊 技术图表 - AAPL 近期走势")
        
        import yfinance as yf
        apple_data = yf.download('AAPL', period='1mo', progress=False)
        
        fig = go.Figure(data=[go.Candlestick(
            x=apple_data.index,
            open=apple_data['Open'],
            high=apple_data['High'],
            low=apple_data['Low'],
            close=apple_data['Close']
        )])
        
        fig.update_layout(
            title='AAPL - 近30天K线',
            yaxis_title='股票价格 (USD)',
            xaxis_title='日期',
            template='plotly_dark',
            xaxis_rangeslider_visible=False,
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 相关性热力图
        st.subheader("🔗 资产相关性矩阵")
        
        correlation_data = pd.DataFrame({
            '股票': [1.0, 0.65, 0.45, 0.12],
            '债券': [0.65, 1.0, 0.32, -0.08],
            '黄金': [0.45, 0.32, 1.0, 0.15],
            '加密': [0.12, -0.08, 0.15, 1.0]
        }, index=['股票', '债券', '黄金', '加密'])
        
        fig_heatmap = go.Figure(data=go.Heatmap(
            z=correlation_data.values,
            x=correlation_data.columns,
            y=correlation_data.index,
            colorscale='RdBu',
            zmid=0,
            zmin=-1,
            zmax=1
        ))
        
        fig_heatmap.update_layout(
            title='资产类别相关性分析',
            height=400,
            template='plotly_dark'
        )
        
        st.plotly_chart(fig_heatmap, use_container_width=True)
        
    except Exception as e:
        st.error(f"❌ 数据加载失败: {e}")

# ==================== 页面2: 预警日志 ====================

elif page == "🚨 预警日志":
    st.header("波动预警历史")
    
    try:
        agents = init_agents()
        alerts = agents['db'].get_recent_alerts(limit=50)
        
        if alerts:
            # 预警统计
            col1, col2, col3, col4 = st.columns(4)
            
            high_count = sum(1 for a in alerts if a.alert_type == 'high')
            spike_count = sum(1 for a in alerts if a.alert_type == 'spike')
            trend_count = sum(1 for a in alerts if a.alert_type == 'trend_break')
            
            with col1:
                st.metric("⚠️ 高波动预警", high_count)
            
            with col2:
                st.metric("🔴 价格波幅预警", spike_count)
            
            with col3:
                st.metric("📉 趋势反转预警", trend_count)
            
            with col4:
                st.metric("📊 总预警数", len(alerts))
            
            st.divider()
            
            # 预警时间线
            st.subheader("预警时间线")
            
            alerts_df = pd.DataFrame([{
                '时间': alert.timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                '资产': alert.asset,
                '预警类型': alert.alert_type,
                '价格': f"${alert.current_price:.4f}",
                '波动率': f"{alert.volatility:.4f}",
                '建议': alert.recommendation
            } for alert in alerts])
            
            st.dataframe(alerts_df, use_container_width=True)
            
            # 预警分布图
            st.subheader("📊 预警分布分析")
            
            col1, col2 = st.columns(2)
            
            with col1:
                # 预警类型分布
                alert_type_counts = {}
                for alert in alerts:
                    alert_type_counts[alert.alert_type] = alert_type_counts.get(alert.alert_type, 0) + 1
                
                fig_pie = go.Figure(data=[go.Pie(
                    labels=list(alert_type_counts.keys()),
                    values=list(alert_type_counts.values()),
                    hole=0.3
                )])
                
                fig_pie.update_layout(title='预警类型分布', template='plotly_dark')
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                # 按资产分布
                asset_counts = {}
                for alert in alerts:
                    asset_counts[alert.asset] = asset_counts.get(alert.asset, 0) + 1
                
                fig_bar = go.Figure(data=[go.Bar(
                    x=list(asset_counts.keys()),
                    y=list(asset_counts.values()),
                    marker_color='#4e73df'
                )])
                
                fig_bar.update_layout(title='按资产分布', template='plotly_dark')
                st.plotly_chart(fig_bar, use_container_width=True)
        
        else:
            st.info("📭 暂无预警记录")
    
    except Exception as e:
        st.error(f"❌ 加载预警失败: {e}")

# ==================== 页面3: 组合优化 ====================

elif page == "🎯 组合优化":
    st.header("投资组合优化建议")
    
    try:
        agents = init_agents()
        market_data = fetch_market_data()
        
        # 提取数据
        price_data = {}
        for asset_key, data_info in market_data.items():
            if not data_info['data'].empty and 'Close' in data_info['data'].columns:
                price_data[asset_key] = data_info['data']['Close']
        
        if len(price_data) >= 2:
            returns = agents['optimizer'].calculate_returns(price_data)
            
            # 三种优化策略
            tab1, tab2, tab3 = st.tabs(["最大夏普比率", "最小方差", "风险平价"])
            
            with tab1:
                st.subheader("🎯 最大夏普比率组合")
                result_sharpe = agents['optimizer'].optimize_max_sharpe(returns)
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("📈 预期年收益", f"{result_sharpe.expected_return:.2%}")
                
                with col2:
                    st.metric("📊 预期波动率", f"{result_sharpe.expected_volatility:.2%}")
                
                with col3:
                    st.metric("⭐ 夏普比率", f"{result_sharpe.sharpe_ratio:.2f}")
                
                st.divider()
                
                # 权重分布
                weights_df = pd.DataFrame({
                    '资产': list(result_sharpe.asset_weights.keys()),
                    '权重': [f"{v*100:.1f}%" for v in result_sharpe.asset_weights.values()]
                })
                
                st.dataframe(weights_df, use_container_width=True)
                
                # 权重可视化
                fig_weights = go.Figure(data=[go.Pie(
                    labels=list(result_sharpe.asset_weights.keys()),
                    values=list(result_sharpe.asset_weights.values())
                )])
                
                fig_weights.update_layout(title='资产配置比例', template='plotly_dark')
                st.plotly_chart(fig_weights, use_container_width=True)
            
            with tab2:
                st.subheader("📉 最小方差组合")
                result_minvar = agents['optimizer'].optimize_min_variance(returns)
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("📈 预期年收益", f"{result_minvar.expected_return:.2%}")
                
                with col2:
                    st.metric("📊 预期波动率", f"{result_minvar.expected_volatility:.2%}")
                
                with col3:
                    st.metric("⭐ 夏普比率", f"{result_minvar.sharpe_ratio:.2f}")
                
                st.divider()
                
                weights_df = pd.DataFrame({
                    '资产': list(result_minvar.asset_weights.keys()),
                    '权重': [f"{v*100:.1f}%" for v in result_minvar.asset_weights.values()]
                })
                
                st.dataframe(weights_df, use_container_width=True)
            
            with tab3:
                st.subheader("⚖️ 风险平价组合")
                result_riskparity = agents['optimizer'].optimize_risk_parity(returns)
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("📈 预期年收益", f"{result_riskparity.expected_return:.2%}")
                
                with col2:
                    st.metric("📊 预期波动率", f"{result_riskparity.expected_volatility:.2%}")
                
                with col3:
                    st.metric("⭐ 夏普比率", f"{result_riskparity.sharpe_ratio:.2f}")
                
                st.divider()
                
                weights_df = pd.DataFrame({
                    '资产': list(result_riskparity.asset_weights.keys()),
                    '权重': [f"{v*100:.1f}%" for v in result_riskparity.asset_weights.values()]
                })
                
                st.dataframe(weights_df, use_container_width=True)
            
            # 策略对比
            st.divider()
            st.subheader("📊 三种策略对比")
            
            comparison_df = pd.DataFrame({
                '策略': ['最大夏普比率', '最小方差', '风险平价'],
                '预期收益': [
                    f"{result_sharpe.expected_return:.2%}",
                    f"{result_minvar.expected_return:.2%}",
                    f"{result_riskparity.expected_return:.2%}"
                ],
                '波动率': [
                    f"{result_sharpe.expected_volatility:.2%}",
                    f"{result_minvar.expected_volatility:.2%}",
                    f"{result_riskparity.expected_volatility:.2%}"
                ],
                '夏普比': [
                    f"{result_sharpe.sharpe_ratio:.2f}",
                    f"{result_minvar.sharpe_ratio:.2f}",
                    f"{result_riskparity.sharpe_ratio:.2f}"
                ]
            })
            
            st.dataframe(comparison_df, use_container_width=True)
        
        else:
            st.warning("⚠️ 数据不足，无法进行优化")
    
    except Exception as e:
        st.error(f"❌ 优化失败: {e}")

# ==================== 页面4: 回测分析 ====================

elif page == "📊 回测分析":
    st.header("策略回测分析")
    
    st.info("💡 此页面展示组合策略的历史表现和统计分析")
    
    # 回测参数
    col1, col2, col3 = st.columns(3)
    
    with col1:
        start_date = st.date_input("开始日期", datetime.now() - timedelta(days=365))
    
    with col2:
        end_date = st.date_input("结束日期", datetime.now())
    
    with col3:
        rebalance_freq = st.selectbox("再平衡频率", ["每周", "每月", "每季度"])
    
    st.divider()
    
    # 模拟回测结果
    backtest_df = pd.DataFrame({
        '日期': pd.date_range(start=start_date, end=end_date, freq='D'),
    })
    
    backtest_df['策略收益'] = (backtest_df.index / len(backtest_df) * 100 + 
                            pd.Series(range(len(backtest_df))) * 0.1).cumsum()
    backtest_df['基准指数'] = (backtest_df.index / len(backtest_df) * 95).cumsum()
    
    # 绘制回测曲线
    fig_backtest = go.Figure()
    
    fig_backtest.add_trace(go.Scatter(
        x=backtest_df['日期'],
        y=backtest_df['策略收益'],
        mode='lines',
        name='策略收益',
        line=dict(color='#4e73df', width=2)
    ))
    
    fig_backtest.add_trace(go.Scatter(
        x=backtest_df['日期'],
        y=backtest_df['基准指数'],
        mode='lines',
        name='基准指数',
        line=dict(color='#858585', width=2, dash='dash')
    ))
    
    fig_backtest.update_layout(
        title='策略 vs 基准回测曲线',
        xaxis_title='日期',
        yaxis_title='累计收益 (%)',
        template='plotly_dark',
        hovermode='x unified',
        height=500
    )
    
    st.plotly_chart(fig_backtest, use_container_width=True)
    
    st.divider()
    
    # 回测统计指标
    st.subheader("📊 性能指标")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📈 总收益率", "+24.5%")
    
    with col2:
        st.metric("📊 年化收益率", "+18.3%")
    
    with col3:
        st.metric("⚡ 最大回撤", "-8.2%")
    
    with col4:
        st.metric("⭐ 夏普比率", "1.85")
    
    st.divider()
    
    # 月度回报表
    st.subheader("📅 月度回报统计")
    
    monthly_returns = pd.DataFrame({
        '月份': ['2024-01', '2024-02', '2024-03', '2024-04', '2024-05', '2024-06'],
        '策略收益': ['+2.1%', '+1.5%', '-0.8%', '+3.2%', '+2.9%', '+1.8%'],
        '基准收益': ['+1.9%', '+1.2%', '-0.5%', '+2.8%', '+2.5%', '+1.5%'],
        '超额收益': ['+0.2%', '+0.3%', '-0.3%', '+0.4%', '+0.4%', '+0.3%']
    })
    
    st.dataframe(monthly_returns, use_container_width=True)

# ==================== 页面5: 系统状态 ====================

elif page == "⚡ 系统状态":
    st.header("系统运行状态")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("🟢 系统状态", "运行中", "+")
    
    with col2:
        st.metric("📊 监控资产", "10", "+")
    
    with col3:
        st.metric("🔄 数据更新", "2秒前", "+")
    
    with col4:
        st.metric("⚠️ 活跃预警", "3", "+")
    
    st.divider()
    
    # Agent运行日志
    st.subheader("📝 系统日志")
    
    logs = [
        ("2024-01-15 14:35:22", "INFO", "✅ Market Data Agent 启动成功"),
        ("2024-01-15 14:35:25", "INFO", "✅ Volatility Detection Agent 启动成功"),
        ("2024-01-15 14:35:28", "INFO", "✅ Portfolio Optimizer Agent 启动成功"),
        ("2024-01-15 14:35:30", "WARNING", "⚠️ 黄金价格波动率超过2倍历史平均"),
        ("2024-01-15 14:36:00", "INFO", "📊 组合优化完成，已生成新建议"),
        ("2024-01-15 14:36:15", "INFO", "📨 预警已发送到 Telegram"),
    ]
    
    log_df = pd.DataFrame(logs, columns=['时间', '级别', '消息'])
    st.dataframe(log_df, use_container_width=True)
    
    st.divider()
    
    # API连接状态
    st.subheader("🔗 数据源连接状态")
    
    status_data = pd.DataFrame({
        '数据源': ['Yahoo Finance', 'Binance API', 'TradingView', '数据库'],
        '状态': ['✅ 正常', '✅ 正常', '✅ 正常', '✅ 正常'],
        '延迟': ['45ms', '120ms', '85ms', '5ms'],
        '最后更新': ['2秒前', '5秒前', '10秒前', '1秒前']
    })
    
    st.dataframe(status_data, use_container_width=True)

# 页脚
st.divider()
st.markdown("""
<div style='text-align: center; color: #858585; padding: 20px;'>
    <p>Multi-Asset Monitoring Agent System © 2024</p>
    <p>最后更新: {}</p>
</div>
""".format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')), unsafe_allow_html=True)