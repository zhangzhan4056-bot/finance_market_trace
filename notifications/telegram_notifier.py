"""
Telegram通知模块
"""

import aiohttp
import logging
from typing import Dict, Optional

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TelegramNotifier:
    """Telegram消息推送"""
    
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"
    
    async def send(self, title: str, message: str, details: Dict = None) -> bool:
        """
        发送Telegram消息
        
        Args:
            title: 消息标题
            message: 消息内容
            details: 详细信息字典
        
        Returns:
            是否发送成功
        """
        try:
            text = f"🚨 *{title}*\n\n{message}"
            
            if details:
                text += "\n\n📊 *详情：*\n"
                for key, value in details.items():
                    text += f"• {key}: `{value}`\n"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.api_url}/sendMessage",
                    json={
                        "chat_id": self.chat_id,
                        "text": text,
                        "parse_mode": "Markdown"
                    },
                    timeout=aiohttp.ClientTimeout(total=10)
                ) as resp:
                    if resp.status == 200:
                        logger.info(f"✅ Telegram: {title}")
                        return True
                    else:
                        logger.error(f"❌ Telegram failed: {await resp.text()}")
                        return False
        
        except Exception as e:
            logger.error(f"❌ Telegram error: {e}")
            return False