#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
接口自动化测试框架演示脚本
展示框架的主要功能和使用方法
"""

import json
import time
from core.test_runner import test_runner
from core.http_client import http_client
from core.validator import validator
from mock.mock_server import mock_server
from utils.logger import logger


def demo_mock_service():
    """演示Mock服务功能"""
    print("\n" + "="*60)
    print("🎭 Mock服务演示")
    print("="*60)
    
    # 启动Mock服务器
    mock_server.start()
    time.sleep(1)  # 等待服务器启动
    
    # 设置Mock数据
    mock_server.add_mock_data(
        "GET /api/demo/users",
        {
            "code": 200,
            "message": "success",
            "data": {
                "users": [
                    {"id": 1, "name": "演示用户1", "email": "demo1@example.com"},
                    {"id": 2, "name": "演示用户2", "email": "demo2@example.com"}
                ],
                "total": 2
            }
        }
    )
    
    # 发送请求到Mock服务器
    response = http_client.get(f"{mock_server.get_url()}/api/demo/users")
    
    print(f"✅ Mock请求成功")
    print(f"   状态码: {response.status_code}")
    print(f"   响应数据: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    
    # 停止Mock服务器
    mock_server.stop()


def demo_interface_association():
    """演示接口关联功能"""
    print("\n" + "="*60)
    print("🔗 接口关联演示")
    print("="*60)
    
    # 启动Mock服务器
    mock_server.start()
    time.sleep(1)
    
    # 设置Mock数据 - 创建用户
    mock_server.add_mock_data(
        "POST /api/demo/users",
        {
            "code": 200,
            "message": "success",
            "data": {
                "id": 100,
                "name": "关联测试用户",
                "email": "association@example.com",
                "created_at": "2024-01-01T10:00:00Z"
            }
        }
    )
    
    # 设置Mock数据 - 获取用户详情
    mock_server.add_mock_data(
        "GET /api/demo/users/100",
        {
            "code": 200,
            "message": "success",
            "data": {
                "id": 100,
                "name": "关联测试用户",
                "email": "association@example.com",
                "created_at": "2024-01-01T10:00:00Z"
            }
        }
    )
    
    # 测试用例1: 创建用户并提取ID
    test_case_1 = {
        "测试编号": "DEMO001",
        "测试用例名称": "创建用户",
        "接口名称": "创建用户",
        "接口url": f"{mock_server.get_url()}/api/demo/users",
        "请求方法": "POST",
        "请求数据类型": "json",
        "请求参数": json.dumps({
            "name": "关联测试用户",
            "email": "association@example.com"
        }),
        "数据库验证": "",
        "关联接口": "",
        "提取变量": json.dumps({
            "user_id": "$.data.id",
            "user_name": "$.data.name"
        }),
        "响应时间(ms)": 1000,
        "预期结果": json.dumps({
            "code": 200,
            "message": "success"
        }),
        "执行结果": ""
    }
    
    # 执行第一个测试
    result_1 = test_runner.run_test_case(test_case_1)
    print(f"✅ 测试1执行完成: {result_1['test_name']}")
    print(f"   提取的用户ID: {validator.get_extracted_var('user_id')}")
    print(f"   提取的用户名: {validator.get_extracted_var('user_name')}")
    
    # 测试用例2: 使用提取的ID获取用户详情
    test_case_2 = {
        "测试编号": "DEMO002",
        "测试用例名称": "获取用户详情",
        "接口名称": "获取用户详情",
        "接口url": f"{mock_server.get_url()}/api/demo/users/${{user_id}}",
        "请求方法": "GET",
        "请求数据类型": "json",
        "请求参数": "",
        "数据库验证": "",
        "关联接口": "DEMO001",
        "提取变量": "",
        "响应时间(ms)": 1000,
        "预期结果": json.dumps({
            "code": 200,
            "message": "success",
            "data": {
                "id": 100,
                "name": "关联测试用户"
            }
        }),
        "执行结果": ""
    }
    
    # 执行第二个测试
    result_2 = test_runner.run_test_case(test_case_2)
    print(f"✅ 测试2执行完成: {result_2['test_name']}")
    print(f"   使用了关联接口提取的用户ID: {validator.get_extracted_var('user_id')}")
    
    # 停止Mock服务器
    mock_server.stop()


def demo_file_upload():
    """演示文件上传功能"""
    print("\n" + "="*60)
    print("📁 文件上传演示")
    print("="*60)
    
    # 启动Mock服务器
    mock_server.start()
    time.sleep(1)
    
    # 设置Mock数据
    mock_server.add_mock_data(
        "POST /api/demo/upload",
        {
            "code": 200,
            "message": "success",
            "data": {
                "file_id": "file_demo_123",
                "filename": "demo.txt",
                "size": 1024,
                "url": "https://example.com/files/demo.txt"
            }
        }
    )
    
    # 创建测试文件
    import os
    os.makedirs("demo_files", exist_ok=True)
    with open("demo_files/demo.txt", "w", encoding="utf-8") as f:
        f.write("这是一个演示文件\n用于测试文件上传功能")
    
    # 上传文件
    response = http_client.upload_file(
        f"{mock_server.get_url()}/api/demo/upload",
        "demo_files/demo.txt",
        "file"
    )
    
    print(f"✅ 文件上传成功")
    print(f"   状态码: {response.status_code}")
    print(f"   响应数据: {json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    
    # 清理测试文件
    import shutil
    if os.path.exists("demo_files"):
        shutil.rmtree("demo_files")
    
    # 停止Mock服务器
    mock_server.stop()


def demo_database_validation():
    """演示数据库验证功能"""
    print("\n" + "="*60)
    print("🗄️  数据库验证演示")
    print("="*60)
    
    # 注意：这里只是演示，实际需要配置真实的数据库连接
    print("📝 数据库验证功能演示")
    print("   1. 支持MySQL、MongoDB、Redis数据库")
    print("   2. 可在测试用例中配置SQL验证语句")
    print("   3. 支持查询结果验证")
    print("   4. 支持数据存在性验证")
    
    # 模拟数据库验证结果
    test_case = {
        "测试编号": "DEMO003",
        "测试用例名称": "数据库验证演示",
        "接口名称": "数据库验证",
        "接口url": "http://example.com/api/demo",
        "请求方法": "GET",
        "请求数据类型": "json",
        "请求参数": "",
        "数据库验证": "SELECT COUNT(*) as count FROM users WHERE status = 'active'",
        "关联接口": "",
        "提取变量": "",
        "响应时间(ms)": 1000,
        "预期结果": "",
        "执行结果": ""
    }
    
    print(f"✅ 数据库验证配置示例")
    print(f"   SQL验证: {test_case['数据库验证']}")


def demo_notification():
    """演示通知功能"""
    print("\n" + "="*60)
    print("📧 通知功能演示")
    print("="*60)
    
    print("📝 支持的通知方式:")
    print("   1. 邮件通知 - 支持SMTP配置")
    print("   2. 企业微信通知 - 支持Webhook")
    print("   3. 钉钉通知 - 支持机器人Webhook")
    
    # 模拟测试报告
    report = {
        "total_count": 10,
        "success_count": 8,
        "fail_count": 2,
        "success_rate": "80.00%"
    }
    
    print(f"✅ 测试报告示例:")
    print(f"   总数: {report['total_count']}")
    print(f"   成功: {report['success_count']}")
    print(f"   失败: {report['fail_count']}")
    print(f"   成功率: {report['success_rate']}")
    
    print("📧 通知功能已配置，可在config.yaml中设置具体参数")


def demo_async_testing():
    """演示异步测试功能"""
    print("\n" + "="*60)
    print("⚡ 异步测试演示")
    print("="*60)
    
    # 启动Mock服务器
    mock_server.start()
    time.sleep(1)
    
    # 设置Mock数据
    mock_server.add_mock_data(
        "GET /api/demo/async1",
        {"code": 200, "data": "异步测试1"}
    )
    mock_server.add_mock_data(
        "GET /api/demo/async2", 
        {"code": 200, "data": "异步测试2"}
    )
    
    # 异步测试用例
    test_cases = [
        {
            "测试编号": "ASYNC001",
            "测试用例名称": "异步测试1",
            "接口名称": "异步接口1",
            "接口url": f"{mock_server.get_url()}/api/demo/async1",
            "请求方法": "GET",
            "请求数据类型": "json",
            "请求参数": "",
            "数据库验证": "",
            "关联接口": "",
            "提取变量": "",
            "响应时间(ms)": 1000,
            "预期结果": "",
            "执行结果": ""
        },
        {
            "测试编号": "ASYNC002",
            "测试用例名称": "异步测试2",
            "接口名称": "异步接口2",
            "接口url": f"{mock_server.get_url()}/api/demo/async2",
            "请求方法": "GET",
            "请求数据类型": "json",
            "请求参数": "",
            "数据库验证": "",
            "关联接口": "",
            "提取变量": "",
            "响应时间(ms)": 1000,
            "预期结果": "",
            "执行结果": ""
        }
    ]
    
    # 异步执行测试
    results = test_runner.run_async_tests(test_cases)
    
    print(f"✅ 异步测试执行完成")
    for i, result in enumerate(results, 1):
        print(f"   测试{i}: {result['test_name']} - {'成功' if result['success'] else '失败'}")
    
    # 停止Mock服务器
    mock_server.stop()


def main():
    """主演示函数"""
    print("🚀 接口自动化测试框架演示")
    print("="*60)
    
    try:
        # 演示各个功能模块
        demo_mock_service()
        demo_interface_association()
        demo_file_upload()
        demo_database_validation()
        demo_notification()
        demo_async_testing()
        
        print("\n" + "="*60)
        print("🎉 演示完成！")
        print("="*60)
        print("📖 更多详细信息请查看 README.md")
        print("🔧 配置文件: config/config.yaml")
        print("📝 示例测试: examples/")
        print("🚀 运行测试: python run_tests.py --create-template")
        
    except Exception as e:
        logger.error(f"演示过程中发生错误: {e}")
        print(f"❌ 演示过程中发生错误: {e}")


if __name__ == "__main__":
    main() 