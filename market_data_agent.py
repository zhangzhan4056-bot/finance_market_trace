"""
行情数据抓取Agent - 支持多个资产类别
"""

import yfinance as yf
import ccxt
import pandas as pd
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MarketDataAgent:
    def __init__(self):
        self.stocks_tickers = {
            'A股': ['000001.SZ', '000858.SZ'],      # 平安银行、五粮液示例
            'US': ['AAPL', 'MSFT', 'GOOGL'],        # 美股示例
            'HK': ['0700.HK', '0005.HK'],           # 港股示例（腾讯、汇丰）
            'Europe': ['SAP.DE', 'ASML.AS'],        # 欧股
            'Japan': ['^N225'],                      # 日经指数
            'Brazil': ['VALE3.SA', 'PETR4.SA'],     # 巴西股
        }
        
        self.commodities = {
            'Gold': 'GC=F',     # 黄金期货
            'Silver': 'SI=F',   # 白银期货
        }
        
        self.crypto_symbols = {
            'Bitcoin': 'BTC/USDT',
            'Ethereum': 'ETH/USDT'
        }
        
        self.crypto_exchange = ccxt.binance()
        
    async def fetch_stock_data(self, ticker: str, period: str = '1d') -> pd.DataFrame:
        """
        获取股票行情数据
        """
        try:
            data = yf.download(ticker, period=period, progress=False)
            logger.info(f"✅ Fetched {ticker}: {len(data)} records")
            return data
        except Exception as e:
            logger.error(f"❌ Failed to fetch {ticker}: {e}")
            return pd.DataFrame()
    
    async def fetch_crypto_data(self, symbol: str, timeframe: str = '1h', limit: int = 100):
        """
        获取加密资产数据
        """
        try:
            ohlcv = await self.crypto_exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            logger.info(f"✅ Fetched {symbol}: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"❌ Failed to fetch {symbol}: {e}")
            return pd.DataFrame()
    
    async def fetch_all_assets(self) -> Dict[str, pd.DataFrame]:
        """
        并发获取所有资产行情
        """
        results = {}
        tasks = []
        
        # 股票任务
        for region, tickers in self.stocks_tickers.items():
            for ticker in tickers:
                tasks.append(self._fetch_and_store(ticker, region, 'stock', results))
        
        # 商品任务
        for commodity, ticker in self.commodities.items():
            tasks.append(self._fetch_and_store(ticker, commodity, 'commodity', results))
        
        # 加密任务
        for crypto, symbol in self.crypto_symbols.items():
            tasks.append(self._fetch_and_store_crypto(symbol, crypto, results))
        
        await asyncio.gather(*tasks)
        return results
    
    async def _fetch_and_store(self, ticker, category, asset_type, results):
        data = await self.fetch_stock_data(ticker)
        results[f"{category}:{ticker}"] = {
            'data': data,
            'type': asset_type,
            'timestamp': datetime.now()
        }
    
    async def _fetch_and_store_crypto(self, symbol, category, results):
        data = await self.fetch_crypto_data(symbol)
        results[f"{category}:{symbol}"] = {
            'data': data,
            'type': 'crypto',
            'timestamp': datetime.now()
        }

# 使用示例
if __name__ == "__main__":
    agent = MarketDataAgent()
    market_data = asyncio.run(agent.fetch_all_assets())
    
    for key, info in market_data.items():
        if not info['data'].empty:
            print(f"\n{key}:")
            print(info['data'].tail(2))