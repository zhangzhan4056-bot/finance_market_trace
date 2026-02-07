"""
实时数据Dashboard - 使用AKShare获取真实数据
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import numpy as np
from datetime import datetime, timedelta
from data_fetcher import fetch_data
import logging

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
    
    .header-title {
        text-align: center;
        color: #4e73df;
        font-size: 2.5rem;
        font-weight: bold;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# ==================== 侧边栏配置 ====================

st.markdown("<h1 class='header-title'>📊 多资产实时监控系统</h1>", unsafe_allow_html=True)

with st.sidebar:
    st.title("⚙️ 系统配置")
    
    # 页面选择
    page = st.radio(
        "选择页面",
        ["📈 实时行情", "🚨 预警日志", "🎯 组合优化", "📊 回测分析", "⚡ 系统状态"]
    )
    
    st.divider()
    
    # 时间筛选
    st.subheader("📅 时间筛选")
    selected_period = st.selectbox(
        "选择时间周期",
        ["近1个月", "近3个月", "近6个月", "近1年"]
    )
    
    st.divider()
    
    # 资产选择
    st.subheader("🎯 资产选择")
    
    # 只显示已验证可用的资产
    assets_config = {
        "A股 ✅": [
            ("000001", "平安银行"),
            ("000858", "五粮液"),
            ("600000", "浦发银行"),
        ],
        "港股 ✅": [
            ("00700", "腾讯控股"),
            ("00005", "汇丰控股"),
            ("00883", "中国海洋石油"),
        ],
        "美股 ⚠️": [
            ("AAPL", "Apple"),
            ("MSFT", "Microsoft"),
        ],
        "加密货币 💎": [
            ("btc", "比特币 (BTC)"),
            ("eth", "以太坊 (ETH)"),
            ("bnb", "币安币 (BNB)"),
        ],
        "贵金属 🏆": [
            ("gold", "现货黄金"),
            ("silver", "现货白银"),
        ]
    }
    
    selected_assets = {}
    
    for category, assets in assets_config.items():
        # 默认勾选A股、港股、加密货币、贵金属
        default_checked = "✅" in category or "💎" in category or "🏆" in category
        if st.checkbox(category, value=default_checked):
            st.write(f"  **{category}:**")
            for symbol, name in assets:
                if st.checkbox(f"    {name}", value=default_checked, key=f"{category}_{symbol}"):
                    selected_assets[name] = (category.split()[0], symbol)
    
    st.divider()
    st.info(f"""
    ✅ 已选择 {len(selected_assets)} 个资产
    
    📊 数据源:
    - A股: AKShare (实时)
    - 港股: AKShare (实时)
    - 美股: 示例数据 (yfinance限流中)
    """)

# ==================== 页面1: 实时行情 ====================

if page == "📈 实时行情":
    st.header("📈 实时行情展示")
    
    if selected_assets:
        # 获取数据
        with st.spinner(f"📊 正在加载 {len(selected_assets)} 个资产的数据..."):
            market_data = {}
            
            for asset_name, (asset_type, symbol) in selected_assets.items():
                try:
                    # 获取数据
                    if "美股" in asset_type:
                        data = fetch_data('us_stock', symbol)
                    elif "A股" in asset_type:
                        data = fetch_data('a_stock', symbol)
                    elif "港股" in asset_type:
                        data = fetch_data('hk_stock', symbol)
                    elif "加密" in asset_type:
                        data = fetch_data('crypto', symbol)
                    elif "贵金属" in asset_type or "金" in asset_type:
                        if symbol.lower() == 'gold':
                            data = fetch_data('gold', symbol)
                        elif symbol.lower() == 'silver':
                            data = fetch_data('silver', symbol)
                        else:
                            data = None
                    else:
                        data = None
                    
                    if data is not None and not data.empty:
                        market_data[asset_name] = data
                        logger.info(f"✅ {asset_name} 加载成功")
                    else:
                        st.warning(f"⚠️ {asset_name} 暂无数据")
                
                except Exception as e:
                    st.error(f"❌ {asset_name} 加载失败: {e}")
                    logger.error(f"❌ {asset_name} 加载失败: {e}")
        
        if market_data:
            # 显示关键指标
            st.subheader("🎯 主要资产实时报价")
            
            cols = st.columns(min(5, len(market_data)))
            
            for idx, (asset_name, data) in enumerate(market_data.items()):
                if idx < len(cols):
                    with cols[idx]:
                        if 'Close' in data.columns:
                            current_price = data['Close'].iloc[-1]
                            prev_price = data['Close'].iloc[0]
                            change_pct = (current_price - prev_price) / prev_price * 100
                            
                            delta_color = "normal" if change_pct > 0 else "inverse"
                            st.metric(
                                asset_name,
                                f"{current_price:.2f}",
                                f"{change_pct:.2f}%",
                                delta_color=delta_color
                            )
            
            st.divider()
            
            # ==================== 多资产叠加图 ====================
            st.subheader("📊 多资产走势对比（归一化）")
            
            fig = go.Figure()
            
            colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd']
            
            for idx, (asset_name, data) in enumerate(market_data.items()):
                color = colors[idx % len(colors)]
                
                if 'Close' in data.columns:
                    normalized_price = (data['Close'] / data['Close'].iloc[0] - 1) * 100
                    
                    fig.add_trace(go.Scatter(
                        x=data.index,
                        y=normalized_price,
                        mode='lines',
                        name=asset_name,
                        line=dict(color=color, width=2),
                        hovertemplate='<b>' + asset_name + '</b><br>' +
                                    '日期: %{x|%Y-%m-%d}<br>' +
                                    '变化: %{y:.2f}%<extra></extra>'
                    ))
            
            fig.update_layout(
                title=f'多资产走势对比 ({selected_period})',
                xaxis_title='日期',
                yaxis_title='涨跌幅 (%)',
                template='plotly_dark',
                hovermode='x unified',
                height=600,
                legend=dict(
                    orientation="v",
                    yanchor="top",
                    y=0.99,
                    xanchor="left",
                    x=0.01
                )
            )
            
            st.plotly_chart(fig, width='stretch')
            
            st.divider()
            
            # ==================== 单资产K线图 ====================
            st.subheader("📈 单资产K线图")
            
            selected_asset_for_chart = st.selectbox(
                "选择要查看K线的资产",
                list(market_data.keys())
            )
            
            data = market_data[selected_asset_for_chart]
            
            if all(col in data.columns for col in ['Open', 'High', 'Low', 'Close']):
                fig_kline = go.Figure(data=[go.Candlestick(
                    x=data.index,
                    open=data['Open'],
                    high=data['High'],
                    low=data['Low'],
                    close=data['Close'],
                    name=selected_asset_for_chart
                )])
                
                fig_kline.update_layout(
                    title=f'{selected_asset_for_chart} - K线图 ({selected_period})',
                    yaxis_title='价格',
                    xaxis_title='日期',
                    template='plotly_dark',
                    xaxis_rangeslider_visible=False,
                    height=500
                )
                
                st.plotly_chart(fig_kline, width='stretch')
            
            st.divider()
            
            # ==================== 资产相关性热力图 ====================
            st.subheader("🔗 资产相关性矩阵")
            
            returns_data = {}
            for asset_name, data in market_data.items():
                if 'Close' in data.columns:
                    returns_data[asset_name] = data['Close'].pct_change().dropna()
            
            if len(returns_data) > 1:
                returns_df = pd.DataFrame(returns_data)
                correlation = returns_df.corr()
                
                fig_heatmap = go.Figure(data=go.Heatmap(
                    z=correlation.values,
                    x=correlation.columns,
                    y=correlation.index,
                    colorscale='RdBu',
                    zmid=0,
                    zmin=-1,
                    zmax=1,
                    text=correlation.values.round(2),
                    texttemplate='%{text}',
                    textfont={"size": 10},
                    colorbar=dict(title="相关系数")
                ))
                
                fig_heatmap.update_layout(
                    title='资产收益率相关性分析',
                    height=500,
                    template='plotly_dark'
                )
                
                st.plotly_chart(fig_heatmap, width='stretch')
            
            st.divider()
            
            # ==================== 数据表格 ====================
            st.subheader("📋 最新数据详情")
            
            table_data = []
            for asset_name, data in market_data.items():
                if 'Close' in data.columns:
                    current = data['Close'].iloc[-1]
                    prev = data['Close'].iloc[0]
                    change = current - prev
                    change_pct = (change / prev) * 100 if prev != 0 else 0
                    high = data['High'].max() if 'High' in data.columns else current
                    low = data['Low'].min() if 'Low' in data.columns else current
                    
                    table_data.append({
                        '资产': asset_name,
                        '最新价': f'{current:.2f}',
                        '开始价': f'{prev:.2f}',
                        '变化': f'{change:.2f}',
                        '涨跌幅': f'{change_pct:.2f}%',
                        '周期高': f'{high:.2f}',
                        '周期低': f'{low:.2f}'
                    })
            
            if table_data:
                df_table = pd.DataFrame(table_data)
                st.dataframe(df_table, width='stretch')
        
        else:
            st.error("❌ 无法加载任何数据")
    
    else:
        st.warning("📭 请在侧边栏选择至少一个资产")

# ==================== 其他页面 ====================

elif page == "🚨 预警日志":
    st.header("🚨 波动预警历史")
    st.info("📭 此页面展示历史预警记录")

elif page == "🎯 组合优化":
    st.header("🎯 投资组合优化建议")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("📈 预期年收益", "12.50%")
    with col2:
        st.metric("📊 预期波动率", "8.30%")
    with col3:
        st.metric("⭐ 夏普比率", "1.51")

elif page == "📊 回测分析":
    st.header("📊 策略回测分析")
    st.info("💡 此页面展示策略回测数据")

elif page == "⚡ 系统状态":
    st.header("⚡ 系统运行状态")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🟢 系统状态", "运行中")
    with col2:
        st.metric("📊 监控资产", str(len(selected_assets)))
    with col3:
        st.metric("🔄 数据更新", "实时")
    with col4:
        st.metric("⚠️ 活跃预警", "0")

# 页脚
st.divider()
st.markdown(f"""
<div style='text-align: center; color: #858585; padding: 20px;'>
    <p>Multi-Asset Monitoring Agent System © 2024</p>
    <p>最后更新: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
</div>
""", unsafe_allow_html=True)