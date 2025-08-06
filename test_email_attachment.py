#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试邮件附件功能
"""

import os
import sys
import zipfile
from datetime import datetime
from utils.notification import notification_manager
from utils.logger import logger

def create_test_attachment():
    """创建测试附件"""
    try:
        # 创建测试目录
        os.makedirs("test_attachment", exist_ok=True)
        
        # 创建测试文件
        test_file = "test_attachment/test_report.html"
        with open(test_file, 'w', encoding='utf-8') as f:
            f.write("""
<!DOCTYPE html>
<html>
<head>
    <title>测试报告</title>
    <meta charset="utf-8">
</head>
<body>
    <h1>接口自动化测试报告</h1>
    <p>测试时间: {}</p>
    <p>测试结果: 成功</p>
    <table border="1">
        <tr>
            <th>测试用例</th>
            <th>状态</th>
            <th>耗时</th>
        </tr>
        <tr>
            <td>测试用例1</td>
            <td>通过</td>
            <td>1.2秒</td>
        </tr>
        <tr>
            <td>测试用例2</td>
            <td>通过</td>
            <td>0.8秒</td>
        </tr>
    </table>
</body>
</html>
            """.format(datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        
        # 创建ZIP文件
        zip_path = "test_attachment.zip"
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk("test_attachment"):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, "test_attachment")
                    zipf.write(file_path, arcname)
        
        logger.info(f"测试附件创建成功: {zip_path}")
        return zip_path
    except Exception as e:
        logger.error(f"创建测试附件失败: {e}")
        return None

def test_email_with_attachment():
    """测试带附件的邮件发送"""
    logger.info("开始测试带附件的邮件发送...")
    
    # 创建测试附件
    attachment_path = create_test_attachment()
    if not attachment_path:
        logger.error("创建测试附件失败")
        return False
    
    # 创建测试报告
    test_report = {
        "total_count": 5,
        "success_count": 4,
        "fail_count": 1,
        "success_rate": "80.00%"
    }
    
    # 设置测试信息
    notification_manager.set_test_info(
        tester="测试用户",
        start_time=datetime.now()
    )
    
    # 发送邮件（带附件）
    success = notification_manager.send_email(
        subject="接口自动化测试报告 - 附件测试",
        content=notification_manager.create_notification_content(test_report),
        attachment_path=attachment_path
    )
    
    if success:
        logger.info("带附件的邮件发送成功")
        return True
    else:
        logger.error("带附件的邮件发送失败")
        return False

def cleanup_test_files():
    """清理测试文件"""
    try:
        import shutil
        if os.path.exists("test_attachment"):
            shutil.rmtree("test_attachment")
        if os.path.exists("test_attachment.zip"):
            os.remove("test_attachment.zip")
        logger.info("测试文件清理完成")
    except Exception as e:
        logger.error(f"清理测试文件失败: {e}")

def main():
    """主函数"""
    logger.info("开始测试邮件附件功能...")
    
    try:
        # 测试带附件的邮件发送
        if test_email_with_attachment():
            logger.info("邮件附件功能测试成功")
            return True
        else:
            logger.error("邮件附件功能测试失败")
            return False
    finally:
        # 清理测试文件
        cleanup_test_files()

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 