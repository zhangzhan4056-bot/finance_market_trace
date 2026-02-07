"""
数据库存储模块 - 用于保存行情、预警和优化结果
"""

import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, db_path: str = 'portfolio.db'):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 预警表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset TEXT NOT NULL,
                alert_type TEXT NOT NULL,
                current_price REAL,
                volatility REAL,
                threshold REAL,
                recommendation TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 优化结果表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS optimization_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                method TEXT NOT NULL,
                weights TEXT NOT NULL,
                expected_return REAL,
                expected_volatility REAL,
                sharpe_ratio REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 市场数据表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS market_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset TEXT NOT NULL,
                price REAL NOT NULL,
                volume REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("✅ Database initialized")
    
    def save_alert(self, alert):
        """保存预警"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO alerts 
            (asset, alert_type, current_price, volatility, threshold, recommendation, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            alert.asset,
            alert.alert_type,
            alert.current_price,
            alert.volatility,
            alert.threshold,
            alert.recommendation,
            alert.timestamp
        ))
        
        conn.commit()
        conn.close()
        logger.info(f"✅ Alert saved: {alert.asset}")
    
    def get_recent_alerts(self, limit: int = 50, hours: int = 24) -> List:
        """获取最近的预警"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM alerts 
            WHERE timestamp > datetime('now', '-' || ? || ' hours')
            ORDER BY timestamp DESC
            LIMIT ?
        ''', (hours, limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        # 转换为Alert对象列表
        from agents.volatility_detection_agent import VolatilityAlert
        
        alerts = []
        for row in rows:
            alert = VolatilityAlert(
                asset=row['asset'],
                current_price=row['current_price'],
                volatility=row['volatility'],
                alert_type=row['alert_type'],
                threshold=row['threshold'],
                timestamp=datetime.fromisoformat(row['timestamp']),
                recommendation=row['recommendation']
            )
            alerts.append(alert)
        
        return alerts
    
    def save_optimization_result(self, result: Dict):
        """保存优化结果"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for method, opt_result in result.items():
            if method == 'timestamp':
                continue
            
            cursor.execute('''
                INSERT INTO optimization_results 
                (method, weights, expected_return, expected_volatility, sharpe_ratio, timestamp)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                method,
                json.dumps(opt_result.asset_weights),
                opt_result.expected_return,
                opt_result.expected_volatility,
                opt_result.sharpe_ratio,
                opt_result.timestamp
            ))
        
        conn.commit()
        conn.close()
        logger.info("✅ Optimization result saved")
    
    def get_optimization_history(self, method: str = None, limit: int = 100):
        """获取优化历史"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        if method:
            cursor.execute('''
                SELECT * FROM optimization_results 
                WHERE method = ?
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (method, limit))
        else:
            cursor.execute('''
                SELECT * FROM optimization_results 
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        results = []
        for row in rows:
            results.append({
                'method': row['method'],
                'weights': json.loads(row['weights']),
                'expected_return': row['expected_return'],
                'expected_volatility': row['expected_volatility'],
                'sharpe_ratio': row['sharpe_ratio'],
                'timestamp': row['timestamp']
            })
        
        return results
    
    def save_market_data(self, asset: str, price: float, volume: float = 0):
        """保存市场数据"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO market_data (asset, price, volume, timestamp)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (asset, price, volume))
        
        conn.commit()
        conn.close()