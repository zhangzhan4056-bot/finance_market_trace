"""
多资产监控Agent系统 - 主程序入口
支持：股票、加密货币、黄金、白银、债券等多类资产
"""

import asyncio
import logging
from datetime import datetime
from config.settings import load_config
from agents.market_data_agent import MarketDataAgent
from agents.volatility_detection_agent import VolatilityDetectionAgent
from agents.portfolio_optimizer_agent import PortfolioOptimizerAgent
from agents.notification_agent import NotificationAgent
from notifications.telegram_notifier import TelegramNotifier
from notifications.email_notifier import EmailNotifier
from database.storage import DatabaseManager
import schedule
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MultiAssetMonitoringAgent:
    """主Agent编排器"""
    
    def __init__(self, config_path: str = 'config/config.yaml'):
        self.config = load_config(config_path)
        
        # 初始化各子Agent
        self.market_data_agent = MarketDataAgent()
        self.volatility_agent = VolatilityDetectionAgent(self.config.get('volatility', {}))
        self.optimizer_agent = PortfolioOptimizerAgent()
        self.notification_agent = NotificationAgent()
        
        # 初始化数据库
        self.db = DatabaseManager(self.config.get('database', {}).get('path', 'portfolio.db'))
        
        # 配置通知渠道
        self._setup_notifiers()
        
        self.running = False
    
    def _setup_notifiers(self):
        """设置通知渠道"""
        # Telegram通知
        if self.config.get('notifications', {}).get('telegram', {}).get('enabled'):
            telegram = TelegramNotifier(
                bot_token=self.config['notifications']['telegram']['token'],
                chat_id=self.config['notifications']['telegram']['chat_id']
            )
            self.notification_agent.add_notifier(telegram)
        
        # 邮件通知
        if self.config.get('notifications', {}).get('email', {}).get('enabled'):
            email = EmailNotifier(
                sender_email=self.config['notifications']['email']['sender'],
                sender_password=self.config['notifications']['email']['password']
            )
            self.notification_agent.add_notifier(email)
    
    async def fetch_market_data(self):
        """获取市场数据"""
        logger.info("📊 Fetching market data...")
        market_data = await self.market_data_agent.fetch_all_assets()
        return market_data
    
    async def detect_volatility(self, market_data: dict):
        """检测波动"""
        logger.info("🔍 Detecting volatility...")
        all_alerts = []
        
        for asset_key, data_info in market_data.items():
            if not data_info['data'].empty:
                alerts = self.volatility_agent.analyze_asset_volatility(
                    asset_key, 
                    data_info['data']
                )
                all_alerts.extend(alerts)
        
        # 去重
        unique_alerts = self.volatility_agent.filter_duplicate_alerts(all_alerts)
        
        if unique_alerts:
            logger.warning(f"🚨 检测到 {len(unique_alerts)} 个预警")
            
            # 发送通知
            for alert in unique_alerts:
                await self.notification_agent.notify_all(
                    title=f"[{alert.alert_type.upper()}] {alert.asset}",
                    message=alert.recommendation,
                    details={
                        "当前价格": f"{alert.current_price:.4f}",
                        "波动率": f"{alert.volatility:.4f}",
                        "阈值": f"{alert.threshold:.4f}",
                        "时间": alert.timestamp.strftime('%Y-%m-%d %H:%M:%S')
                    }
                )
                
                # 保存到数据库
                self.db.save_alert(alert)
        
        return unique_alerts
    
    async def optimize_portfolio(self, market_data: dict):
        """优化投资组合"""
        logger.info("⚙️ Optimizing portfolio...")
        
        # 提取价格数据
        price_data = {}
        for asset_key, data_info in market_data.items():
            if not data_info['data'].empty and 'Close' in data_info['data'].columns:
                price_data[asset_key] = data_info['data']['Close']
        
        if len(price_data) < 2:
            logger.warning("⚠️ Insufficient data for optimization")
            return None
        
        # 计算收益率
        returns = self.optimizer_agent.calculate_returns(price_data)
        
        # 三种优化方法
        max_sharpe_result = self.optimizer_agent.optimize_max_sharpe(returns)
        min_variance_result = self.optimizer_agent.optimize_min_variance(returns)
        risk_parity_result = self.optimizer_agent.optimize_risk_parity(returns)
        
        optimization_results = {
            'max_sharpe': max_sharpe_result,
            'min_variance': min_variance_result,
            'risk_parity': risk_parity_result,
            'timestamp': datetime.now().isoformat()
        }
        
        # 保存结果
        self.db.save_optimization_result(optimization_results)
        
        logger.info("✅ Portfolio optimization completed")
        return optimization_results
    
    async def run_monitoring_cycle(self):
        """运行一个完整的监控周期"""
        try:
            logger.info("=" * 60)
            logger.info(f"📍 Starting monitoring cycle at {datetime.now()}")
            logger.info("=" * 60)
            
            # 1. 获取市场数据
            market_data = await self.fetch_market_data()
            
            # 2. 检测波动
            alerts = await self.detect_volatility(market_data)
            
            # 3. 优化组合
            opt_results = await self.optimize_portfolio(market_data)
            
            logger.info("✅ Monitoring cycle completed")
            
        except Exception as e:
            logger.error(f"❌ Error in monitoring cycle: {e}", exc_info=True)
    
    def schedule_jobs(self):
        """设置定时任务"""
        # 每5分钟运行一次监控
        schedule.every(5).minutes.do(
            lambda: asyncio.run(self.run_monitoring_cycle())
        )
        
        # 每天00:00重新优化组合
        schedule.every().day.at("00:00").do(
            lambda: asyncio.run(self.optimize_portfolio(asyncio.run(self.fetch_market_data())))
        )
        
        logger.info("✅ Jobs scheduled")
    
    def start(self):
        """启动Agent系统"""
        self.running = True
        logger.info("🚀 Starting Multi-Asset Monitoring Agent System")
        
        self.schedule_jobs()
        
        # 主循环
        while self.running:
            schedule.run_pending()
            time.sleep(60)
    
    def stop(self):
        """停止Agent系统"""
        self.running = False
        logger.info("🛑 Stopping system")

if __name__ == "__main__":
    agent_system = MultiAssetMonitoringAgent(config_path='config/config.yaml')
    
    try:
        agent_system.start()
    except KeyboardInterrupt:
        agent_system.stop()