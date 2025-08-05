import smtplib
import requests
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, Any, List
from utils.logger import logger
from utils.config_manager import config_manager


class NotificationManager:
    """通知管理器"""
    
    def __init__(self):
        self.email_config = config_manager.get_email_config()
        self.wechat_config = config_manager.get_wechat_config()
        self.dingtalk_config = config_manager.get_dingtalk_config()
    
    def send_email(self, subject: str, content: str, recipients: List[str] = None) -> bool:
        """发送邮件通知"""
        try:
            if not recipients:
                recipients = self.email_config.get("recipients", [])
            
            msg = MIMEMultipart()
            msg['From'] = self.email_config.get("sender_email")
            msg['To'] = ", ".join(recipients)
            msg['Subject'] = subject
            
            msg.attach(MIMEText(content, 'html', 'utf-8'))
            
            server = smtplib.SMTP(
                self.email_config.get("smtp_server"),
                self.email_config.get("smtp_port")
            )
            server.starttls()
            server.login(
                self.email_config.get("sender_email"),
                self.email_config.get("sender_password")
            )
            
            server.send_message(msg)
            server.quit()
            
            logger.info(f"邮件发送成功: {subject}")
            return True
        except Exception as e:
            logger.error(f"邮件发送失败: {e}")
            return False
    
    def send_wechat(self, content: str) -> bool:
        """发送企业微信通知"""
        try:
            webhook_url = self.wechat_config.get("webhook_url")
            if not webhook_url:
                logger.warning("企业微信webhook未配置")
                return False
            
            data = {
                "msgtype": "text",
                "text": {
                    "content": content
                }
            }
            
            response = requests.post(webhook_url, json=data, timeout=10)
            if response.status_code == 200:
                logger.info("企业微信通知发送成功")
                return True
            else:
                logger.error(f"企业微信通知发送失败: {response.text}")
                return False
        except Exception as e:
            logger.error(f"企业微信通知发送失败: {e}")
            return False
    
    def send_dingtalk(self, content: str) -> bool:
        """发送钉钉通知"""
        try:
            webhook_url = self.dingtalk_config.get("webhook_url")
            if not webhook_url:
                logger.warning("钉钉webhook未配置")
                return False
            
            data = {
                "msgtype": "text",
                "text": {
                    "content": content
                }
            }
            
            response = requests.post(webhook_url, json=data, timeout=10)
            if response.status_code == 200:
                logger.info("钉钉通知发送成功")
                return True
            else:
                logger.error(f"钉钉通知发送失败: {response.text}")
                return False
        except Exception as e:
            logger.error(f"钉钉通知发送失败: {e}")
            return False
    
    def send_notification(self, title: str, content: str, notification_types: List[str] = None) -> Dict[str, bool]:
        """发送通知"""
        if not notification_types:
            notification_types = ["email", "wechat", "dingtalk"]
        
        results = {}
        
        if "email" in notification_types:
            results["email"] = self.send_email(title, content)
        
        if "wechat" in notification_types:
            results["wechat"] = self.send_wechat(f"{title}\n{content}")
        
        if "dingtalk" in notification_types:
            results["dingtalk"] = self.send_dingtalk(f"{title}\n{content}")
        
        return results


# 全局通知管理器实例
notification_manager = NotificationManager() 