"""
行情数据抓取Agent - 完整版
支持：股票、加密货币、商品、债券等多类资产
"""

import yfinance as yf
import ccxt
import pandas as pd
import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import logging
from concurrent.futures import ThreadPoolExecutor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MarketDataAgent:
    """市场数据采集Agent"""
    
    def __init__(self, max_workers: int = 10):
        self.max_workers = max_workers
        
        # 股票配置
        self.stocks_config = {
            'US': ['AAPL', 'MSFT', 'GOOGL', 'TSLA', 'AMZN'],
            'China': ['000001.SZ', '000858.SZ', '600000.SS'],
            'HK': ['0700.HK', '0005.HK', '0883.HK'],
            'Europe': ['SAP.DE', 'ASML.AS', 'MC.PA'],
            'Japan': ['^N225', '0001.T'],
            'Brazil': ['VALE3.SA', 'PETR4.SA']
        }
        
        # 商品配置
        self.commodities_config = {
            'Gold': 'GC=F',
            'Silver': 'SI=F',
            'Oil': 'CL=F',
            'Gas': 'NG=F'
        }
        
        # 债券配置
        self.bonds_config = {
            'US10Y': '^TNX',
            'US2Y': '^IRX',
            'DE10Y': '^STOXX50E'
        }
        
        # 加密配置
        self.crypto_config = {
            'Bitcoin': 'BTC/USDT',
            'Ethereum': 'ETH/USDT',
            'BNB': 'BNB/USDT'
        }
        
        self.crypto_exchange = ccxt.binance({'enableRateLimit': True})
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
    
    async def fetch_stock_data(self, ticker: str, period: str = '1y', 
                               interval: str = '1d') -> pd.DataFrame:
        """
        获取股票数据
        
        Args:
            ticker: 股票代码
            period: 数据周期 ('1d', '5d', '1mo', '3mo', '6mo', '1y')
            interval: 数据间隔 ('1m', '5m', '15m', '30m', '1h', '1d')
        
        Returns:
            OHLCV数据DataFrame
        """
        try:
            loop = asyncio.get_event_loop()
            data = await loop.run_in_executor(
                self.executor,
                lambda: yf.download(
                    ticker,
                    period=period,
                    interval=interval,
                    progress=False
                )
            )
            
            if data.empty:
                logger.warning(f"⚠️ No data for {ticker}")
                return pd.DataFrame()
            
            logger.info(f"✅ Fetched {ticker}: {len(data)} records")
            return data
        
        except Exception as e:
            logger.error(f"❌ Failed to fetch {ticker}: {e}")
            return pd.DataFrame()
    
    async def fetch_crypto_data(self, symbol: str, timeframe: str = '1h', 
                                limit: int = 500) -> pd.DataFrame:
        """
        获取加密货币数据
        
        Args:
            symbol: 交易对 (如 'BTC/USDT')
            timeframe: 时间间隔 ('1m', '5m', '15m', '1h', '4h', '1d')
            limit: 数据条数
        
        Returns:
            OHLCV数据DataFrame
        """
        try:
            loop = asyncio.get_event_loop()
            ohlcv = await loop.run_in_executor(
                self.executor,
                lambda: asyncio.run(self._fetch_crypto_async(symbol, timeframe, limit))
            )
            
            if not ohlcv:
                logger.warning(f"⚠️ No crypto data for {symbol}")
                return pd.DataFrame()
            
            df = pd.DataFrame(
                ohlcv,
                columns=['timestamp', 'open', 'high', 'low', 'close', 'volume']
            )
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            df.set_index('timestamp', inplace=True)
            
            logger.info(f"✅ Fetched {symbol}: {len(df)} records")
            return df
        
        except Exception as e:
            logger.error(f"❌ Failed to fetch {symbol}: {e}")
            return pd.DataFrame()
    
    async def _fetch_crypto_async(self, symbol: str, timeframe: str, limit: int):
        """异步获取加密数据"""
        try:
            await self.crypto_exchange.load_markets()
            ohlcv = await self.crypto_exchange.fetch_ohlcv(
                symbol,
                timeframe=timeframe,
                limit=limit
            )
            return ohlcv
        except Exception as e:
            logger.error(f"❌ Crypto fetch error: {e}")
            return []
    
    async def fetch_stock_snapshot(self, tickers: List[str]) -> Dict[str, Dict]:
        """
        获取股票快照（当前价格和基本信息）
        
        Args:
            tickers: 股票代码列表
        
        Returns:
            包含快照信息的字典
        """
        snapshots = {}
        
        for ticker in tickers:
            try:
                loop = asyncio.get_event_loop()
                data = await loop.run_in_executor(
                    self.executor,
                    lambda t=ticker: yf.Ticker(t)
                )
                
                info = data.info
                history = await self.fetch_stock_data(ticker, period='1d', interval='1m')
                
                if not history.empty:
                    current_price = history['Close'].iloc[-1]
                    prev_close = history['Close'].iloc[0]
                    change_pct = (current_price - prev_close) / prev_close * 100
                else:
                    current_price = info.get('currentPrice', 0)
                    change_pct = 0
                
                snapshots[ticker] = {
                    'price': current_price,
                    'change_pct': change_pct,
                    'market_cap': info.get('marketCap', 0),
                    'volume': info.get('volume', 0),
                    'pe_ratio': info.get('trailingPE', 0),
                    'timestamp': datetime.now().isoformat()
                }
            
            except Exception as e:
                logger.error(f"❌ Failed to get snapshot for {ticker}: {e}")
                snapshots[ticker] = {'error': str(e)}
        
        return snapshots
    
    async def fetch_all_assets(self) -> Dict[str, Dict]:
        """
        获取所有资产数据
        
        Returns:
            包含所有资产数据的字典
        """
        results = {}
        tasks = []
        
        # 股票任务
        for region, tickers in self.stocks_config.items():
            for ticker in tickers:
                task = self._fetch_and_store_stock(ticker, region, results)
                tasks.append(task)
        
        # 商品任务
        for name, ticker in self.commodities_config.items():
            task = self._fetch_and_store_commodity(name, ticker, results)
            tasks.append(task)
        
        # 债券任务
        for name, ticker in self.bonds_config.items():
            task = self._fetch_and_store_bond(name, ticker, results)
            tasks.append(task)
        
        # 加密任务
        for name, symbol in self.crypto_config.items():
            task = self._fetch_and_store_crypto(name, symbol, results)
            tasks.append(task)
        
        # 并发执行所有任务
        await asyncio.gather(*tasks)
        
        logger.info(f"✅ Fetched {len(results)} assets")
        return results
    
    async def _fetch_and_store_stock(self, ticker: str, region: str, results: Dict):
        """存储股票数据"""
        data = await self.fetch_stock_data(ticker, period='1y', interval='1d')
        results[f"STOCK:{region}:{ticker}"] = {
            'data': data,
            'type': 'stock',
            'region': region,
            'timestamp': datetime.now()
        }
    
    async def _fetch_and_store_commodity(self, name: str, ticker: str, results: Dict):
        """存储商品数据"""
        data = await self.fetch_stock_data(ticker, period='1y', interval='1d')
        results[f"COMMODITY:{name}"] = {
            'data': data,
            'type': 'commodity',
            'timestamp': datetime.now()
        }
    
    async def _fetch_and_store_bond(self, name: str, ticker: str, results: Dict):
        """存储债券数据"""
        data = await self.fetch_stock_data(ticker, period='1y', interval='1d')
        results[f"BOND:{name}"] = {
            'data': data,
            'type': 'bond',
            'timestamp': datetime.now()
        }
    
    async def _fetch_and_store_crypto(self, name: str, symbol: str, results: Dict):
        """存储加密数据"""
        data = await self.fetch_crypto_data(symbol, timeframe='1h', limit=500)
        results[f"CRYPTO:{name}"] = {
            'data': data,
            'type': 'crypto',
            'timestamp': datetime.now()
        }
    
    def get_market_hours_status(self) -> Dict[str, str]:
        """
        获取全球市场交易状态
        
        Returns:
            各市场开盘状态
        """
        from datetime import datetime, timezone
        import pytz
        
        now_utc = datetime.now(timezone.utc)
        
        markets = {
            'US': ('US/Eastern', 9, 16),
            'Europe': ('Europe/London', 8, 16),
            'Asia': ('Asia/Tokyo', 9, 15),
            'Hong Kong': ('Asia/Hong_Kong', 9, 16),
            'China': ('Asia/Shanghai', 9, 15),
        }
        
        status = {}
        for market, (tz_str, open_hour, close_hour) in markets.items():
            tz = pytz.timezone(tz_str)
            market_time = now_utc.astimezone(tz)
            
            is_open = open_hour <= market_time.hour < close_hour and \
                     market_time.weekday() < 5  # 工作日
            
            status[market] = "OPEN" if is_open else "CLOSED"
        
        return status