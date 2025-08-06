#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Allure报告查看工具
用于快速启动本地服务器来查看Allure报告
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def find_allure_report():
    """查找Allure报告目录"""
    possible_paths = [
        "reports/allure-report",
        "allure-report",
        "report",
        "."
    ]
    
    for path in possible_paths:
        if os.path.exists(path) and os.path.exists(os.path.join(path, "index.html")):
            return path
    
    return None

def start_http_server(port=8080):
    """启动HTTP服务器"""
    try:
        # 检查端口是否被占用
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', port))
        sock.close()
        
        if result == 0:
            print(f"⚠️  端口 {port} 已被占用，尝试使用端口 {port + 1}")
            port += 1
        
        print(f"🚀 启动本地服务器在端口 {port}...")
        print(f"📊 请在浏览器中访问: http://localhost:{port}")
        print("按 Ctrl+C 停止服务器")
        
        # 启动服务器
        subprocess.run([sys.executable, "-m", "http.server", str(port)], cwd=os.getcwd())
        
    except KeyboardInterrupt:
        print("\n🛑 服务器已停止")
    except Exception as e:
        print(f"❌ 启动服务器失败: {e}")

def main():
    print("🔍 查找Allure报告...")
    
    # 查找报告目录
    report_path = find_allure_report()
    
    if not report_path:
        print("❌ 未找到Allure报告目录")
        print("请确保在包含Allure报告的目录中运行此脚本")
        print("或者将Allure报告解压到当前目录")
        return
    
    print(f"✅ 找到Allure报告: {report_path}")
    
    # 切换到报告目录
    os.chdir(report_path)
    print(f"📁 切换到目录: {os.getcwd()}")
    
    # 询问用户是否要自动打开浏览器
    try:
        choice = input("是否自动打开浏览器？(y/n): ").lower().strip()
        if choice in ['y', 'yes', '是']:
            print("🌐 3秒后自动打开浏览器...")
            time.sleep(3)
            webbrowser.open(f"http://localhost:8080")
    except KeyboardInterrupt:
        pass
    
    # 启动服务器
    start_http_server()

if __name__ == "__main__":
    main() 