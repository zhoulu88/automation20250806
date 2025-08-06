#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整的邮件附件测试脚本
"""

import os
import sys
from datetime import datetime
from utils.notification import notification_manager
from utils.logger import logger

def test_complete_email_with_allure():
    """测试完整的邮件附件功能（包含Allure报告）"""
    logger.info("开始测试完整的邮件附件功能...")
    
    # 创建测试报告
    test_report = {
        "total_count": 3,
        "success_count": 2,
        "fail_count": 1,
        "success_rate": "66.67%"
    }
    
    # 设置测试信息
    notification_manager.set_test_info(
        tester="测试用户",
        start_time=datetime.now()
    )
    
    # 发送通知（只发送邮件，包含Allure报告）
    results = notification_manager.send_notification(
        test_report, 
        notification_types=["email"], 
        include_allure=True
    )
    
    if results.get("email", False):
        logger.info("✅ 完整的邮件附件功能测试成功")
        return True
    else:
        logger.error("❌ 完整的邮件附件功能测试失败")
        return False

def main():
    """主函数"""
    logger.info("开始测试完整的邮件附件功能...")
    
    # 测试完整的邮件附件功能
    if test_complete_email_with_allure():
        logger.info("🎉 所有测试通过！")
        print("\n✅ 邮件附件功能测试成功！")
        print("📧 邮件已发送，包含Allure报告附件")
        print("📊 Allure报告已生成在: reports/allure-report/")
        return True
    else:
        logger.error("❌ 邮件附件功能测试失败")
        print("\n❌ 邮件附件功能测试失败")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 