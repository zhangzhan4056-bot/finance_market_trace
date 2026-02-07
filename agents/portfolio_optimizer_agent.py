"""
组合优化与全天候策略Agent
使用Modern Portfolio Theory (MPT) 和 Risk Parity 策略
"""

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from typing import Dict, Tuple, List
from dataclasses import dataclass
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class OptimizationResult:
    asset_weights: Dict[str, float]
    expected_return: float
    expected_volatility: float
    sharpe_ratio: float
    optimization_method: str
    timestamp: str

class PortfolioOptimizerAgent:
    def __init__(self):
        pass
    
    def calculate_returns(self, price_data: Dict[str, pd.Series]) -> pd.DataFrame:
        """
        计算资产日收益率
        """
        returns_data = {}
        
        for asset_name, prices in price_data.items():
            if len(prices) > 1:
                returns = prices.pct_change().dropna()
                returns_data[asset_name] = returns
        
        returns_df = pd.DataFrame(returns_data)
        return returns_df.dropna()
    
    def optimize_max_sharpe(self, returns_df: pd.DataFrame, risk_free_rate: float = 0.02) -> OptimizationResult:
        """
        最大化夏普比率 (Maximum Sharpe Ratio)
        """
        n_assets = returns_df.shape[1]
        
        # 期望收益和协方差矩阵（年化）
        mean_returns = returns_df.mean() * 252
        cov_matrix = returns_df.cov() * 252
        
        # 目标函数：负夏普比率（minimize）
        def negative_sharpe(weights):
            portfolio_return = np.sum(mean_returns * weights)
            portfolio_volatility = np.sqrt(np.dot(weights, np.dot(cov_matrix, weights)))
            sharpe = (portfolio_return - risk_free_rate) / portfolio_volatility if portfolio_volatility > 0 else 0
            return -sharpe
        
        # 约束条件
        constraints = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        bounds = tuple((0, 1) for _ in range(n_assets))
        
        # 初始权重
        initial_weights = np.array([1 / n_assets] * n_assets)
        
        # 优化
        result = minimize(
            negative_sharpe,
            initial_weights,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        optimal_weights = result.x
        portfolio_return = np.sum(mean_returns * optimal_weights)
        portfolio_volatility = np.sqrt(np.dot(optimal_weights, np.dot(cov_matrix, optimal_weights)))
        sharpe = (portfolio_return - risk_free_rate) / portfolio_volatility
        
        return OptimizationResult(
            asset_weights=dict(zip(returns_df.columns, optimal_weights)),
            expected_return=portfolio_return,
            expected_volatility=portfolio_volatility,
            sharpe_ratio=sharpe,
            optimization_method='max_sharpe',
            timestamp=pd.Timestamp.now().isoformat()
        )
    
    def optimize_min_variance(self, returns_df: pd.DataFrame) -> OptimizationResult:
        """
        最小方差组合 (Minimum Variance Portfolio)
        """
        n_assets = returns_df.shape[1]
        
        mean_returns = returns_df.mean() * 252
        cov_matrix = returns_df.cov() * 252
        
        def portfolio_volatility(weights):
            return np.sqrt(np.dot(weights, np.dot(cov_matrix, weights)))
        
        constraints = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        bounds = tuple((0, 1) for _ in range(n_assets))
        initial_weights = np.array([1 / n_assets] * n_assets)
        
        result = minimize(
            portfolio_volatility,
            initial_weights,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        optimal_weights = result.x
        portfolio_return = np.sum(mean_returns * optimal_weights)
        portfolio_volatility = np.sqrt(np.dot(optimal_weights, np.dot(cov_matrix, optimal_weights)))
        
        return OptimizationResult(
            asset_weights=dict(zip(returns_df.columns, optimal_weights)),
            expected_return=portfolio_return,
            expected_volatility=portfolio_volatility,
            sharpe_ratio=(portfolio_return - 0.02) / portfolio_volatility if portfolio_volatility > 0 else 0,
            optimization_method='min_variance',
            timestamp=pd.Timestamp.now().isoformat()
        )
    
    def optimize_risk_parity(self, returns_df: pd.DataFrame) -> OptimizationResult:
        """
        风险平价组合 (Risk Parity Portfolio)
        每项资产对组合风险的贡献相等
        """
        n_assets = returns_df.shape[1]
        
        mean_returns = returns_df.mean() * 252
        cov_matrix = returns_df.cov() * 252
        
        def risk_parity_objective(weights):
            # 计算每项资产的风险贡献
            portfolio_vol = np.sqrt(np.dot(weights, np.dot(cov_matrix, weights)))
            marginal_contrib = np.dot(cov_matrix, weights) / portfolio_vol if portfolio_vol > 0 else np.ones(n_assets)
            risk_contrib = weights * marginal_contrib
            
            # 最小化风险贡献的方差
            target_contrib = portfolio_vol / n_assets
            return np.sum((risk_contrib - target_contrib) ** 2)
        
        constraints = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        bounds = tuple((0, 1) for _ in range(n_assets))
        initial_weights = np.array([1 / n_assets] * n_assets)
        
        result = minimize(
            risk_parity_objective,
            initial_weights,
            method='SLSQP',
            bounds=bounds,
            constraints=constraints
        )
        
        optimal_weights = result.x
        portfolio_return = np.sum(mean_returns * optimal_weights)
        portfolio_volatility = np.sqrt(np.dot(optimal_weights, np.dot(cov_matrix, optimal_weights)))
        
        return OptimizationResult(
            asset_weights=dict(zip(returns_df.columns, optimal_weights)),
            expected_return=portfolio_return,
            expected_volatility=portfolio_volatility,
            sharpe_ratio=(portfolio_return - 0.02) / portfolio_volatility if portfolio_volatility > 0 else 0,
            optimization_method='risk_parity',
            timestamp=pd.Timestamp.now().isoformat()
        )

# 使用示例
if __name__ == "__main__":
    import yfinance as yf
    
    optimizer = PortfolioOptimizerAgent()
    
    # 获取样本数据
    tickers = ['AAPL', 'MSFT', 'GOOGL', 'JPM']
    data = {}
    
    for ticker in tickers:
        data[ticker] = yf.download(ticker, period='1y', progress=False)['Close']
    
    # 计算收益率
    returns = optimizer.calculate_returns(data)
    
    # 三种优化方法
    print("📊 最大夏普比率组合：")
    result1 = optimizer.optimize_max_sharpe(returns)
    print(f"  权重: {result1.asset_weights}")
    print(f"  预期收益: {result1.expected_return:.2%}, 波动率: {result1.expected_volatility:.2%}, 夏普比: {result1.sharpe_ratio:.2f}")
    
    print("\n📊 最小方差组合：")
    result2 = optimizer.optimize_min_variance(returns)
    print(f"  权重: {result2.asset_weights}")
    print(f"  预期收益: {result2.expected_return:.2%}, 波动率: {result2.expected_volatility:.2%}")
    
    print("\n📊 风险平价组合：")
    result3 = optimizer.optimize_risk_parity(returns)
    print(f"  权重: {result3.asset_weights}")
    print(f"  预期收益: {result3.expected_return:.2%}, 波动率: {result3.expected_volatility:.2%}")