"""
邮件通知模块
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import asyncio
import logging
from typing import Dict, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EmailNotifier:
    """邮件推送"""
    
    def __init__(self, sender_email: str, sender_password: str, 
                 smtp_server: str = "smtp.gmail.com", smtp_port: int = 587):
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
    
    async def send(self, title: str, message: str, 
                   receiver_emails: List[str] = None, 
                   details: Dict = None) -> bool:
        """
        发送邮件
        
        Args:
            title: 邮件标题
            message: 邮件内容
            receiver_emails: 收件人列表
            details: 详细信息
        
        Returns:
            是否发送成功
        """
        try:
            if not receiver_emails:
                logger.warning("⚠️ No receiver emails specified")
                return False
            
            msg = MIMEMultipart()
            msg['From'] = self.sender_email
            msg['To'] = ', '.join(receiver_emails)
            msg['Subject'] = f"🚨 {title}"
            
            body = f"{message}\n\n"
            if details:
                body += "详情：\n"
                for key, value in details.items():
                    body += f"• {key}: {value}\n"
            
            msg.attach(MIMEText(body, 'plain'))
            
            # 在线程池中执行
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self._send_smtp, msg, receiver_emails)
            
            logger.info(f"✅ Email sent to {receiver_emails}: {title}")
            return True
        
        except Exception as e:
            logger.error(f"❌ Email error: {e}")
            return False
    
    def _send_smtp(self, msg, receiver_emails):
        """同步SMTP发送"""
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
        except Exception as e:
            logger.error(f"❌ SMTP error: {e}")
            raise