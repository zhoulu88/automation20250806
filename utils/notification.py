import smtplib
import requests
import json
import time
import os
import subprocess
import zipfile
from datetime import datetime, timedelta
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict, Any, List
from utils.logger import logger
from utils.config_manager import config_manager


class NotificationManager:
    """通知管理器"""
    
    def __init__(self):
        self.email_config = config_manager.get_email_config()
        self.wechat_config = config_manager.get_wechat_config()
        self.dingtalk_config = config_manager.get_dingtalk_config()
        self.test_start_time = None
        self.test_tester = "斯蒂芬周"  # 默认测试人员
    
    def set_test_info(self, tester: str = None, start_time: datetime = None):
        """设置测试信息"""
        if tester:
            self.test_tester = tester
        if start_time:
            self.test_start_time = start_time
        else:
            self.test_start_time = datetime.now()
    
    def format_duration(self, duration_seconds: float) -> str:
        """格式化耗时"""
        duration = timedelta(seconds=int(duration_seconds))
        hours = duration.seconds // 3600
        minutes = (duration.seconds % 3600) // 60
        seconds = duration.seconds % 60
        return f"{hours}:{minutes:02d}:{seconds:02d}"
    
    def create_notification_content(self, report: Dict[str, Any]) -> str:
        """创建通知内容"""
        # 计算耗时
        if self.test_start_time:
            duration = (datetime.now() - self.test_start_time).total_seconds()
            duration_str = self.format_duration(duration)
        else:
            duration_str = "0:00:00"
        
        # 格式化成功率
        success_rate = report.get('success_rate', '0%')
        
        content = f"""测试人员: {self.test_tester}
开始时间: {self.test_start_time.strftime('%Y-%m-%d %H:%M:%S') if self.test_start_time else '未知'}
合计耗时: {duration_str}
测试结果: 共{report.get('total_count', 0)}个，失败{report.get('fail_count', 0)}个，通过率={success_rate}"""
        
        return content
    
    def generate_allure_report(self) -> str:
        """生成Allure报告"""
        try:
            # 确保reports目录存在
            os.makedirs("reports", exist_ok=True)
            os.makedirs("reports/allure-results", exist_ok=True)
            os.makedirs("reports/allure-report", exist_ok=True)
            
            # 检查是否有Allure结果文件
            results_dir = "reports/allure-results"
            if not os.path.exists(results_dir) or not os.listdir(results_dir):
                logger.warning("没有找到Allure结果文件，尝试从pytest结果生成")
                # 尝试从pytest结果生成Allure结果
                pytest_cmd = [
                    "pytest", 
                    "--alluredir=reports/allure-results",
                    "--clean-alluredir"
                ]
                subprocess.run(pytest_cmd, capture_output=True, text=True)
            
            # 生成Allure报告
            cmd = [
                "allure", "generate", 
                "reports/allure-results", 
                "--clean", 
                "-o", "reports/allure-report"
            ]
            
            logger.info(f"执行Allure命令: {' '.join(cmd)}")
            # 在Windows上使用shell=True
            result = subprocess.run(cmd, capture_output=True, text=True, shell=True)
            
            if result.returncode == 0:
                logger.info("Allure报告生成成功")
                report_path = "reports/allure-report"
                if os.path.exists(report_path) and os.listdir(report_path):
                    return report_path
                else:
                    logger.error("Allure报告目录为空")
                    return None
            else:
                logger.error(f"Allure报告生成失败: {result.stderr}")
                return None
        except Exception as e:
            logger.error(f"生成Allure报告异常: {e}")
            return None
    
    def create_allure_zip(self, allure_report_path: str) -> str:
        """创建Allure报告的ZIP文件"""
        try:
            if not allure_report_path or not os.path.exists(allure_report_path):
                return None
            
            zip_path = "reports/allure-report.zip"
            
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for root, dirs, files in os.walk(allure_report_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        arcname = os.path.relpath(file_path, allure_report_path)
                        zipf.write(file_path, arcname)
            
            logger.info(f"Allure报告ZIP文件创建成功: {zip_path}")
            return zip_path
        except Exception as e:
            logger.error(f"创建Allure报告ZIP文件失败: {e}")
            return None
    
    def send_email(self, subject: str, body: str, attachment_path: str = None) -> bool:
        """发送邮件"""
        try:
            # 创建邮件对象
            msg = MIMEMultipart()
            msg['From'] = self.email_config['sender_email']
            msg['To'] = ", ".join(self.email_config.get('recipients', []))
            msg['Subject'] = subject

            # 如果有附件，添加查看说明
            if attachment_path and os.path.exists(attachment_path):
                allure_instructions = """

=== Allure报告查看说明 ===
由于浏览器安全限制，直接打开附件中的index.html可能无法正常显示数据。
请按以下步骤正确查看Allure报告：

方法1：使用Python启动本地服务器
1. 解压附件到本地文件夹
2. 在解压后的文件夹中打开命令行
3. 运行命令：python -m http.server 8080
4. 在浏览器中访问：http://localhost:8080

方法2：使用Allure serve命令
1. 解压附件到本地文件夹
2. 在解压后的文件夹中打开命令行
3. 运行命令：allure serve .
4. 浏览器会自动打开报告页面

方法3：使用VS Code Live Server扩展
1. 在VS Code中安装Live Server扩展
2. 解压附件到本地文件夹
3. 在VS Code中打开该文件夹
4. 右键点击index.html，选择"Open with Live Server"

推荐使用方法1或方法2，这样可以确保报告正常显示所有数据。
"""
                body += allure_instructions

            # 设置邮件正文
            msg.attach(MIMEText(body, 'plain', 'utf-8'))

            # 添加附件
            if attachment_path and os.path.exists(attachment_path):
                try:
                    with open(attachment_path, "rb") as attachment:
                        part = MIMEBase('application', 'zip')
                        part.set_payload(attachment.read())
                    
                    encoders.encode_base64(part)
                    filename = os.path.basename(attachment_path)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename="{filename}"'
                    )
                    msg.attach(part)
                    logger.info(f"邮件附件添加成功: {attachment_path}")
                except Exception as e:
                    logger.error(f"添加邮件附件失败: {e}")
            elif attachment_path:
                logger.warning(f"附件文件不存在: {attachment_path}")

            # 发送邮件
            server = smtplib.SMTP_SSL(
                self.email_config['smtp_server'],
                self.email_config['smtp_port']
            )
            server.login(
                self.email_config['sender_email'],
                self.email_config['sender_password']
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
                result = response.json()
                if result.get('errcode') == 0:
                    logger.info("企业微信通知发送成功")
                    return True
                else:
                    logger.error(f"企业微信通知发送失败: {result}")
                    return False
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
            
            # 钉钉机器人需要签名验证
            import time
            import hmac
            import hashlib
            import base64
            import urllib.parse
            
            timestamp = str(round(time.time() * 1000))
            secret = self.dingtalk_config.get("secret", "")
            
            if secret:
                # 计算签名
                string_to_sign = f'{timestamp}\n{secret}'
                hmac_code = hmac.new(
                    secret.encode('utf-8'),
                    string_to_sign.encode('utf-8'),
                    digestmod=hashlib.sha256
                ).digest()
                sign = urllib.parse.quote_plus(base64.b64encode(hmac_code))
                
                # 添加签名到URL
                if '?' in webhook_url:
                    webhook_url += f'&timestamp={timestamp}&sign={sign}'
                else:
                    webhook_url += f'?timestamp={timestamp}&sign={sign}'
            
            data = {
                "msgtype": "text",
                "text": {
                    "content": content
                }
            }
            
            response = requests.post(webhook_url, json=data, timeout=10)
            if response.status_code == 200:
                result = response.json()
                if result.get('errcode') == 0:
                    logger.info("钉钉通知发送成功")
                    return True
                else:
                    logger.error(f"钉钉通知发送失败: {result}")
                    return False
            else:
                logger.error(f"钉钉通知发送失败: {response.text}")
                return False
        except Exception as e:
            logger.error(f"钉钉通知发送失败: {e}")
            return False
    
    def send_notification(self, report: Dict[str, Any], notification_types: List[str] = None, include_allure: bool = True) -> Dict[str, bool]:
        """发送通知"""
        if not notification_types:
            notification_types = ["email", "wechat", "dingtalk"]
        
        # 创建通知内容
        content = self.create_notification_content(report)
        title = "接口自动化测试报告"
        
        # 生成Allure报告并创建ZIP文件
        attachment_path = None
        if include_allure and "email" in notification_types:
            logger.info("开始生成Allure报告...")
            allure_report_path = self.generate_allure_report()
            if allure_report_path:
                logger.info("开始创建Allure报告ZIP文件...")
                attachment_path = self.create_allure_zip(allure_report_path)
                if attachment_path:
                    logger.info(f"Allure报告ZIP文件创建成功: {attachment_path}")
                else:
                    logger.warning("Allure报告ZIP文件创建失败")
            else:
                logger.warning("Allure报告生成失败，邮件将不包含附件")
        
        results = {}
        
        if "email" in notification_types:
            results["email"] = self.send_email(title, content, attachment_path=attachment_path)
        
        if "wechat" in notification_types:
            results["wechat"] = self.send_wechat(f"{title}\n{content}")
        
        if "dingtalk" in notification_types:
            results["dingtalk"] = self.send_dingtalk(f"{title}\n{content}")
        
        return results


# 全局通知管理器实例
notification_manager = NotificationManager() 