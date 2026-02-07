"""
通知协调Agent - 支持多渠道通知
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import asyncio
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NotificationBase(ABC):
    """通知基类"""
    
    @abstractmethod
    async def send(self, title: str, message: str, details: Dict = None) -> bool:
        """发送通知"""
        pass

class NotificationAgent:
    """通知协调Agent"""
    
    def __init__(self):
        self.notifiers: List[NotificationBase] = []
        self.notification_history: List[Dict] = []
        self.max_history = 1000
    
    def add_notifier(self, notifier: NotificationBase):
        """添加通知器"""
        self.notifiers.append(notifier)
        logger.info(f"✅ Added notifier: {notifier.__class__.__name__}")
    
    async def notify_all(self, title: str, message: str, 
                        details: Dict = None) -> bool:
        """向所有渠道发送通知"""
        if not self.notifiers:
            logger.warning("⚠️ No notifiers configured")
            return False
        
        logger.info(f"📨 Sending notification: {title}")
        
        tasks = [
            notifier.send(title, message, details) 
            for notifier in self.notifiers
        ]
        
        results = await asyncio.gather(*tasks)
        
        # 记录通知历史
        self._record_notification(title, message, results)
        
        return all(results) if results else False
    
    async def notify_selective(self, title: str, message: str, 
                              notifier_types: List[str] = None,
                              details: Dict = None) -> bool:
        """有选择性地发送通知"""
        if not notifier_types:
            return await self.notify_all(title, message, details)
        
        tasks = [
            notifier.send(title, message, details)
            for notifier in self.notifiers
            if any(t in notifier.__class__.__name__ for t in notifier_types)
        ]
        
        results = await asyncio.gather(*tasks)
        return all(results) if results else False
    
    def _record_notification(self, title: str, message: str, results: List[bool]):
        """记录通知历史"""
        record = {
            'timestamp': asyncio.get_event_loop().time(),
            'title': title,
            'message': message,
            'results': results,
            'success': all(results) if results else False
        }
        
        self.notification_history.append(record)
        
        # 保持历史记录在限制以内
        if len(self.notification_history) > self.max_history:
            self.notification_history.pop(0)
    
    def get_notification_history(self, limit: int = 100) -> List[Dict]:
        """获取通知历史"""
        return self.notification_history[-limit:]
    
    def clear_history(self):
        """清空历史"""
        self.notification_history.clear()
        logger.info("✅ Notification history cleared")