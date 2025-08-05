#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
接口自动化测试框架主运行脚本
支持从Excel文件运行测试、生成报告、发送通知
"""

import argparse
import sys
import os
from datetime import datetime
from core.test_runner import test_runner
from utils.excel_manager import create_test_case_template
from utils.logger import logger
from utils.database import db_manager


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="接口自动化测试框架")
    parser.add_argument("--excel", "-e", help="Excel测试用例文件路径")
    parser.add_argument("--create-template", "-t", action="store_true", help="创建Excel模板")
    parser.add_argument("--report", "-r", action="store_true", help="生成测试报告")
    parser.add_argument("--notify", "-n", action="store_true", help="发送通知")
    parser.add_argument("--async", "-a", action="store_true", help="异步运行测试")
    
    args = parser.parse_args()
    
    try:
        if args.create_template:
            # 创建Excel模板
            logger.info("创建Excel测试用例模板...")
            success = create_test_case_template("test_cases.xlsx")
            if success:
                logger.info("Excel模板创建成功: test_cases.xlsx")
                print("✅ Excel模板创建成功: test_cases.xlsx")
                print("请编辑该文件，添加您的测试用例数据")
            else:
                logger.error("Excel模板创建失败")
                print("❌ Excel模板创建失败")
            return
        
        if args.excel:
            # 从Excel文件运行测试
            if not os.path.exists(args.excel):
                logger.error(f"Excel文件不存在: {args.excel}")
                print(f"❌ Excel文件不存在: {args.excel}")
                return
            
            logger.info(f"开始从Excel文件运行测试: {args.excel}")
            print(f"🚀 开始运行测试: {args.excel}")
            
            # 运行测试
            results = test_runner.run_from_excel(args.excel)
            
            # 生成报告
            if args.report:
                report = test_runner.generate_report()
                print(f"\n📊 测试报告:")
                print(f"   总数: {report['total_count']}")
                print(f"   成功: {report['success_count']}")
                print(f"   失败: {report['fail_count']}")
                print(f"   成功率: {report['success_rate']}")
            
            # 发送通知
            if args.notify:
                report = test_runner.generate_report()
                test_runner.send_notification(report)
                print("📧 通知已发送")
            
            print("✅ 测试执行完成")
            
        else:
            # 显示帮助信息
            print("接口自动化测试框架")
            print("\n使用方法:")
            print("  python run_tests.py --create-template          # 创建Excel模板")
            print("  python run_tests.py --excel test_cases.xlsx    # 从Excel运行测试")
            print("  python run_tests.py --excel test_cases.xlsx --report --notify  # 运行测试并生成报告、发送通知")
            print("\n更多选项:")
            print("  --async, -a    异步运行测试")
            print("  --report, -r   生成测试报告")
            print("  --notify, -n   发送通知")
    
    except KeyboardInterrupt:
        logger.info("用户中断测试")
        print("\n⏹️  测试被用户中断")
    except Exception as e:
        logger.error(f"运行测试时发生错误: {e}")
        print(f"❌ 运行测试时发生错误: {e}")
    finally:
        # 关闭数据库连接
        db_manager.close_connections()


if __name__ == "__main__":
    main() 