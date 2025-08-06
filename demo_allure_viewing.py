#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Allure报告查看演示
展示如何正确查看Allure报告
"""

import os
import webbrowser
import time
import subprocess
import sys

def demo_allure_viewing():
    """演示Allure报告查看方法"""
    print("🎯 Allure报告查看演示")
    print("=" * 50)
    
    # 检查Allure报告是否存在
    report_path = "reports/allure-report"
    if not os.path.exists(report_path):
        print("❌ 未找到Allure报告，请先运行测试生成报告")
        return
    
    print(f"✅ 找到Allure报告: {report_path}")
    print()
    
    # 演示问题
    print("🔍 问题演示:")
    print("1. 直接打开index.html文件")
    print("   - 结果：页面空白或404错误")
    print("   - 原因：浏览器安全策略限制")
    print()
    
    # 演示解决方案
    print("💡 解决方案演示:")
    print("1. 使用HTTP服务器访问")
    print("2. 在浏览器中访问: http://localhost:8080")
    print()
    
    # 询问用户是否要启动演示
    try:
        choice = input("是否启动演示服务器？(y/n): ").lower().strip()
        if choice in ['y', 'yes', '是']:
            print("\n🚀 启动演示服务器...")
            print("📊 请在浏览器中访问: http://localhost:8080")
            print("⏹️  按 Ctrl+C 停止服务器")
            print("-" * 50)
            
            # 切换到报告目录并启动服务器
            os.chdir(report_path)
            subprocess.run([sys.executable, "-m", "http.server", "8080"])
            
    except KeyboardInterrupt:
        print("\n🛑 演示结束")
    except Exception as e:
        print(f"❌ 演示失败: {e}")

if __name__ == "__main__":
    demo_allure_viewing() 