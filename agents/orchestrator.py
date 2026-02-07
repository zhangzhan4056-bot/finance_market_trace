"""
LangGraph编排 - 多Agent工作流协调
"""

from langgraph.graph import StateGraph, END
from typing import TypedDict, List, Dict, Any
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PortfolioState(TypedDict):
    """Agent工作流状态"""
    market_data: Dict[str, Any]
    volatility_alerts: List[Dict]
    optimization_results: Dict[str, Any]
    notifications_sent: List[str]
    timestamp: str
    error: str

class WorkflowOrchestrator:
    """工作流编排器"""
    
    def __init__(self, agents_dict: Dict):
        self.agents = agents_dict
        self.workflow = self._build_workflow()
    
    def _build_workflow(self):
        """构建LangGraph工作流"""
        workflow = StateGraph(PortfolioState)
        
        # 添加节点
        workflow.add_node("fetch_data", self._fetch_data_node)
        workflow.add_node("detect_volatility", self._detect_volatility_node)
        workflow.add_node("optimize_portfolio", self._optimize_portfolio_node)
        workflow.add_node("send_notifications", self._send_notifications_node)
        workflow.add_node("log_results", self._log_results_node)
        
        # 添加边
        workflow.add_edge("fetch_data", "detect_volatility")
        workflow.add_edge("detect_volatility", "optimize_portfolio")
        workflow.add_edge("optimize_portfolio", "send_notifications")
        workflow.add_edge("send_notifications", "log_results")
        workflow.add_edge("log_results", END)
        
        workflow.set_entry_point("fetch_data")
        
        return workflow.compile()
    
    def _fetch_data_node(self, state: PortfolioState) -> PortfolioState:
        """数据获取节点"""
        logger.info("📊 Fetching market data...")
        try:
            import asyncio
            market_data = asyncio.run(self.agents['market_data'].fetch_all_assets())
            state['market_data'] = market_data
            state['timestamp'] = datetime.now().isoformat()
            logger.info("✅ Market data fetched successfully")
        except Exception as e:
            logger.error(f"❌ Failed to fetch data: {e}")
            state['error'] = str(e)
        
        return state
    
    def _detect_volatility_node(self, state: PortfolioState) -> PortfolioState:
        """波动检测节点"""
        logger.info("🔍 Detecting volatility...")
        try:
            all_alerts = []
            market_data = state.get('market_data', {})
            
            for asset_key, data_info in market_data.items():
                if not data_info['data'].empty:
                    alerts = self.agents['volatility'].analyze_asset_volatility(
                        asset_key,
                        data_info['data']
                    )
                    all_alerts.extend(alerts)
            
            # 去重
            unique_alerts = self.agents['volatility'].filter_duplicate_alerts(all_alerts)
            
            # 转换为字典列表便于序列化
            alerts_list = []
            for alert in unique_alerts:
                alerts_list.append({
                    'asset': alert.asset,
                    'alert_type': alert.alert_type,
                    'current_price': alert.current_price,
                    'volatility': alert.volatility,
                    'threshold': alert.threshold,
                    'recommendation': alert.recommendation,
                    'timestamp': alert.timestamp.isoformat()
                })
            
            state['volatility_alerts'] = alerts_list
            logger.info(f"✅ Detected {len(alerts_list)} alerts")
        
        except Exception as e:
            logger.error(f"❌ Volatility detection failed: {e}")
            state['error'] = str(e)
        
        return state
    
    def _optimize_portfolio_node(self, state: PortfolioState) -> PortfolioState:
        """组合优化节点"""
        logger.info("⚙️ Optimizing portfolio...")
        try:
            market_data = state.get('market_data', {})
            
            # 提取价格数据
            price_data = {}
            for asset_key, data_info in market_data.items():
                if not data_info['data'].empty and 'Close' in data_info['data'].columns:
                    price_data[asset_key] = data_info['data']['Close']
            
            if len(price_data) >= 2:
                returns = self.agents['optimizer'].calculate_returns(price_data)
                
                # 运行三种优化
                max_sharpe = self.agents['optimizer'].optimize_max_sharpe(returns)
                min_variance = self.agents['optimizer'].optimize_min_variance(returns)
                risk_parity = self.agents['optimizer'].optimize_risk_parity(returns)
                
                state['optimization_results'] = {
                    'max_sharpe': {
                        'weights': max_sharpe.asset_weights,
                        'expected_return': max_sharpe.expected_return,
                        'expected_volatility': max_sharpe.expected_volatility,
                        'sharpe_ratio': max_sharpe.sharpe_ratio
                    },
                    'min_variance': {
                        'weights': min_variance.asset_weights,
                        'expected_return': min_variance.expected_return,
                        'expected_volatility': min_variance.expected_volatility,
                        'sharpe_ratio': min_variance.sharpe_ratio
                    },
                    'risk_parity': {
                        'weights': risk_parity.asset_weights,
                        'expected_return': risk_parity.expected_return,
                        'expected_volatility': risk_parity.expected_volatility,
                        'sharpe_ratio': risk_parity.sharpe_ratio
                    }
                }
                logger.info("✅ Portfolio optimization completed")
            else:
                logger.warning("⚠️ Insufficient data for optimization")
        
        except Exception as e:
            logger.error(f"❌ Optimization failed: {e}")
            state['error'] = str(e)
        
        return state
    
    def _send_notifications_node(self, state: PortfolioState) -> PortfolioState:
        """发送通知节点"""
        logger.info("📨 Sending notifications...")
        try:
            import asyncio
            
            notifications_sent = []
            
            # 发送预警通知
            for alert in state.get('volatility_alerts', []):
                asyncio.run(self.agents['notification'].notify_all(
                    title=f"[{alert['alert_type'].upper()}] {alert['asset']}",
                    message=alert['recommendation'],
                    details={
                        "当前价格": f"{alert['current_price']:.4f}",
                        "波动率": f"{alert['volatility']:.4f}",
                        "时间": alert['timestamp']
                    }
                ))
                notifications_sent.append(f"{alert['asset']}:{alert['alert_type']}")
            
            state['notifications_sent'] = notifications_sent
            logger.info(f"✅ Sent {len(notifications_sent)} notifications")
        
        except Exception as e:
            logger.error(f"❌ Notification failed: {e}")
            state['error'] = str(e)
        
        return state
    
    def _log_results_node(self, state: PortfolioState) -> PortfolioState:
        """日志记录节点"""
        logger.info("💾 Logging results...")
        try:
            # 保存预警
            for alert in state.get('volatility_alerts', []):
                self.agents['db'].save_alert_dict(alert)
            
            # 保存优化结果
            if state.get('optimization_results'):
                self.agents['db'].save_optimization_result(state['optimization_results'])
            
            logger.info("✅ Results logged successfully")
        
        except Exception as e:
            logger.error(f"❌ Logging failed: {e}")
            state['error'] = str(e)
        
        return state
    
    def execute_workflow(self) -> PortfolioState:
        """执行工作流"""
        initial_state = PortfolioState(
            market_data={},
            volatility_alerts=[],
            optimization_results={},
            notifications_sent=[],
            timestamp=datetime.now().isoformat(),
            error=""
        )
        
        result = self.workflow.invoke(initial_state)
        return result