"""
数据库存储扩展 - 额外的高级查询和分析功能
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManagerExtended:
    """数据库管理扩展"""
    
    def __init__(self, db_path: str = 'portfolio.db'):
        self.db_path = db_path
    
    def save_alert_dict(self, alert_dict: Dict) -> bool:
        """保存预警字典"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO alerts 
                (asset, alert_type, current_price, volatility, threshold, recommendation, timestamp)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                alert_dict['asset'],
                alert_dict['alert_type'],
                alert_dict['current_price'],
                alert_dict['volatility'],
                alert_dict['threshold'],
                alert_dict['recommendation'],
                alert_dict['timestamp']
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            logger.error(f"❌ Failed to save alert: {e}")
            return False
    
    def get_alert_statistics(self, days: int = 7) -> Dict:
        """获取预警统计信息"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # 总预警数
            cursor.execute('''
                SELECT COUNT(*) FROM alerts 
                WHERE timestamp > datetime('now', '-' || ? || ' days')
            ''', (days,))
            total_alerts = cursor.fetchone()[0]
            
            # 按类型统计
            cursor.execute('''
                SELECT alert_type, COUNT(*) as count FROM alerts 
                WHERE timestamp > datetime('now', '-' || ? || ' days')
                GROUP BY alert_type
            ''', (days,))
            type_stats = dict(cursor.fetchall())
            
            # 按资产统计
            cursor.execute('''
                SELECT asset, COUNT(*) as count FROM alerts 
                WHERE timestamp > datetime('now', '-' || ? || ' days')
                GROUP BY asset
                ORDER BY count DESC
                LIMIT 10
            ''', (days,))
            asset_stats = dict(cursor.fetchall())
            
            conn.close()
            
            return {
                'total_alerts': total_alerts,
                'by_type': type_stats,
                'by_asset': asset_stats,
                'period_days': days
            }
        
        except Exception as e:
            logger.error(f"❌ Failed to get statistics: {e}")
            return {}
    
    def get_optimization_comparison(self, limit: int = 10) -> Dict:
        """获取最近优化结果对比"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM optimization_results
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
            
            results = cursor.fetchall()
            conn.close()
            
            comparison = {
                'max_sharpe': [],
                'min_variance': [],
                'risk_parity': []
            }
            
            for row in results:
                method = row['method']
                comparison[method].append({
                    'timestamp': row['timestamp'],
                    'expected_return': row['expected_return'],
                    'expected_volatility': row['expected_volatility'],
                    'sharpe_ratio': row['sharpe_ratio'],
                    'weights': json.loads(row['weights'])
                })
            
            return comparison
        
        except Exception as e:
            logger.error(f"❌ Failed to get comparison: {e}")
            return {}
    
    def export_alerts_to_csv(self, output_path: str, days: int = 30) -> bool:
        """导出预警数据到CSV"""
        try:
            import csv
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT asset, alert_type, current_price, volatility, threshold, recommendation, timestamp
                FROM alerts
                WHERE timestamp > datetime('now', '-' || ? || ' days')
                ORDER BY timestamp DESC
            ''', (days,))
            
            rows = cursor.fetchall()
            conn.close()
            
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['资产', '预警类型', '价格', '波动率', '阈值', '建议', '时间'])
                writer.writerows(rows)
            
            logger.info(f"✅ Alerts exported to {output_path}")
            return True
        
        except Exception as e:
            logger.error(f"❌ Failed to export: {e}")
            return False