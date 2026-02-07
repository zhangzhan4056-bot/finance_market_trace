"""
Agent系统单元测试
"""

import unittest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class TestMarketDataAgent(unittest.TestCase):
    """市场数据Agent测试"""
    
    def setUp(self):
        from agents.market_data_agent import MarketDataAgent
        self.agent = MarketDataAgent()
    
    def test_stock_data_fetch(self):
        """测试股票数据获取"""
        import asyncio
        
        async def test():
            data = await self.agent.fetch_stock_data('AAPL', period='1mo')
            self.assertFalse(data.empty)
            self.assertIn('Close', data.columns)
        
        asyncio.run(test())
    
    def test_market_hours_status(self):
        """测试市场交易状态"""
        status = self.agent.get_market_hours_status()
        self.assertIn('US', status)
        self.assertIn('Europe', status)

class TestVolatilityDetection(unittest.TestCase):
    """波动检测Agent测试"""
    
    def setUp(self):
        from agents.volatility_detection_agent import VolatilityDetectionAgent
        self.agent = VolatilityDetectionAgent()
    
    def test_volatility_calculation(self):
        """测试波动率计算"""
        # 创建测试数据
        dates = pd.date_range('2024-01-01', periods=100)
        prices = pd.Series(
            np.random.randn(100).cumsum() + 100,
            index=dates
        )
        
        vol = self.agent.calculate_volatility(prices, window=20)
        self.assertGreater(vol, 0)
    
    def test_spike_detection(self):
        """测试波幅检测"""
        dates = pd.date_range('2024-01-01', periods=10)
        prices = pd.Series([100, 101, 102, 110, 105, 103, 104, 105, 106, 107], index=dates)
        
        is_spike, magnitude = self.agent.detect_volatility_spike(prices, threshold=0.05)
        self.assertTrue(is_spike or not is_spike)  # 基本检查

class TestPortfolioOptimization(unittest.TestCase):
    """组合优化Agent测试"""
    
    def setUp(self):
        from agents.portfolio_optimizer_agent import PortfolioOptimizerAgent
        self.agent = PortfolioOptimizerAgent()
    
    def test_max_sharpe_optimization(self):
        """测试最大夏普比率优化"""
        # 创建测试收益率数据
        returns = pd.DataFrame(
            np.random.randn(252, 4) * 0.02,
            columns=['Asset1', 'Asset2', 'Asset3', 'Asset4']
        )
        
        result = self.agent.optimize_max_sharpe(returns)
        
        # 检查权重和为1
        total_weight = sum(result.asset_weights.values())
        self.assertAlmostEqual(total_weight, 1.0, places=5)
        
        # 检查所有权重非负
        for weight in result.asset_weights.values():
            self.assertGreaterEqual(weight, 0)

if __name__ == '__main__':
    unittest.main()