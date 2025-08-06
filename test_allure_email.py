#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试Allure报告生成和邮件附件功能
"""

import os
import sys
import subprocess
from datetime import datetime
from utils.notification import notification_manager
from utils.logger import logger

def create_test_allure_results():
    """创建测试用的Allure结果文件"""
    try:
        # 确保目录存在
        os.makedirs("reports/allure-results", exist_ok=True)
        
        # 创建一个简单的测试结果文件
        test_result = {
            "name": "test_example",
            "status": "passed",
            "start": int(datetime.now().timestamp() * 1000),
            "stop": int(datetime.now().timestamp() * 1000),
            "description": "测试示例",
            "fullName": "test_example",
            "labels": [
                {"name": "suite", "value": "测试套件"},
                {"name": "testClass", "value": "TestExample"}
            ],
            "steps": [
                {
                    "name": "执行测试步骤",
                    "status": "passed",
                    "start": int(datetime.now().timestamp() * 1000),
                    "stop": int(datetime.now().timestamp() * 1000)
                }
            ]
        }
        
        import json
        result_file = "reports/allure-results/test-result.json"
        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(test_result, f, ensure_ascii=False, indent=2)
        
        logger.info(f"测试Allure结果文件创建成功: {result_file}")
        return True
    except Exception as e:
        logger.error(f"创建测试Allure结果文件失败: {e}")
        return False

def test_allure_report_generation():
    """测试Allure报告生成"""
    logger.info("开始测试Allure报告生成...")
    
    # 创建测试结果
    if not create_test_allure_results():
        return False
    
    # 生成Allure报告
    allure_report_path = notification_manager.generate_allure_report()
    if allure_report_path:
        logger.info(f"Allure报告生成成功: {allure_report_path}")
        return True
    else:
        logger.error("Allure报告生成失败")
        return False

def test_allure_zip_creation():
    """测试Allure报告ZIP文件创建"""
    logger.info("开始测试Allure报告ZIP文件创建...")
    
    allure_report_path = "reports/allure-report"
    if not os.path.exists(allure_report_path):
        logger.error("Allure报告目录不存在")
        return False
    
    zip_path = notification_manager.create_allure_zip(allure_report_path)
    if zip_path and os.path.exists(zip_path):
        logger.info(f"Allure报告ZIP文件创建成功: {zip_path}")
        return True
    else:
        logger.error("Allure报告ZIP文件创建失败")
        return False

def test_email_with_attachment():
    """测试带附件的邮件发送"""
    logger.info("开始测试带附件的邮件发送...")
    
    # 创建测试报告
    test_report = {
        "total_count": 5,
        "success_count": 4,
        "fail_count": 1,
        "success_rate": "80.00%"
    }
    
    # 发送通知（只发送邮件）
    results = notification_manager.send_notification(
        test_report, 
        notification_types=["email"], 
        include_allure=True
    )
    
    if results.get("email", False):
        logger.info("带附件的邮件发送成功")
        return True
    else:
        logger.error("带附件的邮件发送失败")
        return False

def main():
    """主函数"""
    logger.info("开始测试Allure报告和邮件附件功能...")
    
    # 测试1: Allure报告生成
    if not test_allure_report_generation():
        logger.error("Allure报告生成测试失败")
        return False
    
    # 测试2: Allure报告ZIP文件创建
    if not test_allure_zip_creation():
        logger.error("Allure报告ZIP文件创建测试失败")
        return False
    
    # 测试3: 带附件的邮件发送
    if not test_email_with_attachment():
        logger.error("带附件的邮件发送测试失败")
        return False
    
    logger.info("所有测试通过！")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 