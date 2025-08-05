#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
接口自动化测试框架快速启动脚本
"""

import os
import sys
import subprocess


def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print("❌ 错误: 需要Python 3.8或更高版本")
        print(f"当前版本: {sys.version}")
        return False
    print(f"✅ Python版本检查通过: {sys.version}")
    return True


def install_dependencies():
    """安装依赖包"""
    print("\n📦 安装依赖包...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ 依赖包安装成功")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 依赖包安装失败: {e}")
        return False


def create_directories():
    """创建必要的目录"""
    directories = ["logs", "reports", "test_files"]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
    print("✅ 目录创建完成")


def create_template():
    """创建Excel模板"""
    print("\n📝 创建Excel测试用例模板...")
    try:
        from utils.excel_manager import create_test_case_template
        success = create_test_case_template("test_cases.xlsx")
        if success:
            print("✅ Excel模板创建成功: test_cases.xlsx")
            return True
        else:
            print("❌ Excel模板创建失败")
            return False
    except Exception as e:
        print(f"❌ Excel模板创建失败: {e}")
        return False


def run_demo():
    """运行演示"""
    print("\n🎭 运行框架演示...")
    try:
        subprocess.check_call([sys.executable, "demo.py"])
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ 演示运行失败: {e}")
        return False


def show_help():
    """显示帮助信息"""
    print("\n" + "="*60)
    print("🚀 接口自动化测试框架")
    print("="*60)
    print("\n📖 使用指南:")
    print("1. 编辑 config/config.yaml 配置您的环境")
    print("2. 编辑 test_cases.xlsx 添加您的测试用例")
    print("3. 运行测试: python run_tests.py --excel test_cases.xlsx")
    print("4. 查看示例: examples/")
    print("5. 查看文档: README.md")
    print("\n🔧 常用命令:")
    print("  python run_tests.py --create-template          # 创建Excel模板")
    print("  python run_tests.py --excel test_cases.xlsx    # 从Excel运行测试")
    print("  python run_tests.py --excel test_cases.xlsx --report --notify  # 运行测试并生成报告、发送通知")
    print("  pytest examples/ -v                           # 运行pytest测试")
    print("  python demo.py                                # 运行演示")
    print("\n📧 配置说明:")
    print("- 数据库配置: config/config.yaml -> database")
    print("- 邮件配置: config/config.yaml -> email")
    print("- 环境配置: config/config.yaml -> environments")
    print("- 通知配置: config/config.yaml -> wechat/dingtalk")


def main():
    """主函数"""
    print("🚀 接口自动化测试框架快速启动")
    print("="*60)
    
    # 检查Python版本
    if not check_python_version():
        return
    
    # 安装依赖
    if not install_dependencies():
        return
    
    # 创建目录
    create_directories()
    
    # 创建Excel模板
    if not create_template():
        return
    
    # 询问是否运行演示
    try:
        choice = input("\n🎭 是否运行框架演示? (y/n): ").lower().strip()
        if choice in ['y', 'yes', '是']:
            run_demo()
    except KeyboardInterrupt:
        print("\n⏹️  用户取消")
    
    # 显示帮助信息
    show_help()
    
    print("\n🎉 框架初始化完成！")
    print("📖 详细使用说明请查看 README.md")


if __name__ == "__main__":
    main() 