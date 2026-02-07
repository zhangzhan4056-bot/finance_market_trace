"""
消息推送Agent - 支持多种通知渠道
"""

from abc import ABC, abstractmethod
from typing import Dict, List
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import asyncio
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class NotificationBase(ABC):
    @abstractmethod
    async def send(self, title: str, message: str, details: Dict = None) -> bool:
        pass

class TelegramNotifier(NotificationBase):
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}"
    
    async def send(self, title: str, message: str, details: Dict = None) -> bool:
        try:
            import aiohttp
            
            text = f"🚨 *{title}*\n\n{message}"
            if details:
                text += "\n\n📊 详情：\n"
                for key, value in details.items():
                    text += f"• {key}: {value}\n"
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.api_url}/sendMessage",
                    json={"chat_id": self.chat_id, "text": text, "parse_mode": "Markdown"}
                ) as resp:
                    if resp.status == 200:
                        logger.info(f"✅ Telegram notification sent: {title}")
                        return True
                    else:
                        logger.error(f"❌ Telegram notification failed: {await resp.text()}")
                        return False
        except Exception as e:
            logger.error(f"❌ Telegram error: {e}")
            return False

class EmailNotifier(NotificationBase):
    def __init__(self, sender_email: str, sender_password: str, smtp_server: str = "smtp.gmail.com"):
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.smtp_server = smtp_server
    
    async def send(self, title: str, message: str, receiver_email: str, details: Dict = None) -> bool:
        try:
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = receiver_email
            msg['Subject'] = f"🚨 [{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {title}"
            
            body = f"{message}\n\n"
            if details:
                body += "详情：\n"
                for key, value in details.items():
                    body += f"• {key}: {value}\n"
            
            msg.attach(MIMEText(body, 'plain'))
            
            # 使用线程池执行同步SMTP操作
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._send_smtp, msg, receiver_email)
            
            logger.info(f"✅ Email sent to {receiver_email}: {title}")
            return True
        except Exception as e:
            logger.error(f"❌ Email error: {e}")
            return False
    
    def _send_smtp(self, msg, receiver_email):
        """同步SMTP发送"""
        with smtplib.SMTP(self.smtp_server, 587) as server:
            server.starttls()
            server.login(self.sender_email, self.sender_password)
            server.send_message(msg)

class NotificationAgent:
    def __init__(self):
        self.notifiers: List[NotificationBase] = []
    
    def add_notifier(self, notifier: NotificationBase):
        """添加通知器"""
        self.notifiers.append(notifier)
    
    async def notify_all(self, title: str, message: str, details: Dict = None) -> bool:
        """向所有渠道发送通知"""
        tasks = [notifier.send(title, message, details) for notifier in self.notifiers]
        results = await asyncio.gather(*tasks)
        return all(results)

# 使用示例
if __name__ == "__main__":
    agent = NotificationAgent()
    
    # 添加Telegram通知
    telegram = TelegramNotifier(bot_token="YOUR_BOT_TOKEN", chat_id="YOUR_CHAT_ID")
    agent.add_notifier(telegram)
    
    # 发送预警
    asyncio.run(agent.notify_all(
        title="黄金价格异常波动",
        message="黄金价格在过去30分钟内上涨3.5%",
        details={
            "当前价格": "$1950/oz",
            "日内涨幅": "+3.5%",
            "推荐行动": "监控突发新闻或央行政策"
        }
    ))