"""
波动检测与预警Agent
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from dataclasses import dataclass
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class VolatilityAlert:
    asset: str
    current_price: float
    volatility: float
    alert_type: str  # 'high', 'spike', 'trend_break'
    threshold: float
    timestamp: datetime
    recommendation: str

class VolatilityDetectionAgent:
    def __init__(self, config: Dict = None):
        self.config = config or {
            'volatility_window': 20,           # 波动率计算窗口（日线）
            'volatility_multiplier': 2.0,      # 波动率倍数阈值
            'spike_threshold': 0.03,            # 单次波幅超3%为spike
            'alert_cooldown': 300,              # 预警冷却时间（秒）
        }
        self.last_alerts = {}  # 防止重复预警
    
    def calculate_volatility(self, price_data: pd.Series, window: int = 20) -> float:
        """
        计算已实现波动率 (Realized Volatility)
        """
        returns = price_data.pct_change().dropna()
        volatility = returns.rolling(window=window).std().iloc[-1]
        return volatility if not np.isnan(volatility) else 0
    
    def detect_volatility_spike(self, price_data: pd.Series, threshold: float = 0.03) -> Tuple[bool, float]:
        """
        检测单次价格波幅是否超过阈值
        """
        if len(price_data) < 2:
            return False, 0
        
        latest_return = abs(price_data.pct_change().iloc[-1])
        is_spike = latest_return > threshold
        return is_spike, latest_return
    
    def calculate_atr(self, df: pd.DataFrame, period: int = 14) -> float:
        """
        计算Average True Range (ATR) - 适合动态阈值
        """
        if 'High' not in df or 'Low' not in df or 'Close' not in df:
            return 0
        
        df['TR'] = np.maximum(
            df['High'] - df['Low'],
            np.maximum(
                abs(df['High'] - df['Close'].shift()),
                abs(df['Low'] - df['Close'].shift())
            )
        )
        
        atr = df['TR'].rolling(window=period).mean().iloc[-1]
        return atr if not np.isnan(atr) else 0
    
    def analyze_asset_volatility(self, asset_key: str, price_data: pd.DataFrame) -> List[VolatilityAlert]:
        """
        分析单个资产波动，返回预警列表
        """
        alerts = []
        
        if price_data.empty or len(price_data) < 2:
            return alerts
        
        close_prices = price_data['Close']
        
        # 检测1：历史波动率超过均值
        volatility = self.calculate_volatility(close_prices, window=self.config['volatility_window'])
        avg_volatility = self.calculate_volatility(close_prices, window=self.config['volatility_window'] * 4)
        
        if volatility > avg_volatility * self.config['volatility_multiplier']:
            alerts.append(VolatilityAlert(
                asset=asset_key,
                current_price=close_prices.iloc[-1],
                volatility=volatility,
                alert_type='high',
                threshold=avg_volatility * self.config['volatility_multiplier'],
                timestamp=datetime.now(),
                recommendation=f"波动率({volatility:.4f})超过历史均值{self.config['volatility_multiplier']}倍，建议降仓或对冲"
            ))
        
        # 检测2：单次波幅超过阈值（Spike检测）
        is_spike, spike_magnitude = self.detect_volatility_spike(close_prices, threshold=self.config['spike_threshold'])
        if is_spike:
            alerts.append(VolatilityAlert(
                asset=asset_key,
                current_price=close_prices.iloc[-1],
                volatility=spike_magnitude,
                alert_type='spike',
                threshold=self.config['spike_threshold'],
                timestamp=datetime.now(),
                recommendation=f"价格在短期内大幅波动({spike_magnitude:.2%})，可能存在重大事件或市场异动"
            ))
        
        # 检测3：趋势反转 (可用Bollinger Band或移动均线)
        sma_20 = close_prices.rolling(window=20).mean().iloc[-1]
        sma_50 = close_prices.rolling(window=50).mean().iloc[-1]
        current_price = close_prices.iloc[-1]
        
        if (current_price > sma_20 and sma_20 < sma_50) or (current_price < sma_20 and sma_20 > sma_50):
            alerts.append(VolatilityAlert(
                asset=asset_key,
                current_price=current_price,
                volatility=volatility,
                alert_type='trend_break',
                threshold=0,
                timestamp=datetime.now(),
                recommendation=f"可能出现趋势反转，价格{current_price:.2f}穿越关键均线"
            ))
        
        return alerts
    
    def filter_duplicate_alerts(self, alerts: List[VolatilityAlert]) -> List[VolatilityAlert]:
        """
        去重预警，防止同一资产短时间内重复推送
        """
        filtered = []
        now = datetime.now()
        
        for alert in alerts:
            key = f"{alert.asset}:{alert.alert_type}"
            last_alert_time = self.last_alerts.get(key)
            
            if last_alert_time is None or (now - last_alert_time).total_seconds() > self.config['alert_cooldown']:
                filtered.append(alert)
                self.last_alerts[key] = now
        
        return filtered

# 使用示例
if __name__ == "__main__":
    # 示例数据
    import yfinance as yf
    
    detector = VolatilityDetectionAgent()
    
    # 获取Apple数据
    apple_data = yf.download('AAPL', period='3mo', progress=False)
    
    # 检测波动
    alerts = detector.analyze_asset_volatility('US:AAPL', apple_data)
    
    # 过滤重复
    unique_alerts = detector.filter_duplicate_alerts(alerts)
    
    print(f"🚨 检测到 {len(unique_alerts)} 个预警：")
    for alert in unique_alerts:
        print(f"  - {alert.asset}: {alert.alert_type} - {alert.recommendation}")