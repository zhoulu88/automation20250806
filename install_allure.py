#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查和安装Allure命令行工具
"""

import subprocess
import sys
import os
from utils.logger import logger

def check_allure_installed():
    """检查Allure是否已安装"""
    try:
        result = subprocess.run(["allure", "--version"], capture_output=True, text=True)
        if result.returncode == 0:
            logger.info(f"Allure已安装，版本: {result.stdout.strip()}")
            return True
        else:
            logger.warning("Allure命令执行失败")
            return False
    except FileNotFoundError:
        logger.warning("Allure未安装")
        return False
    except Exception as e:
        logger.error(f"检查Allure安装状态时出错: {e}")
        return False

def install_allure_windows():
    """在Windows上安装Allure"""
    try:
        logger.info("开始安装Allure...")
        
        # 使用scoop安装Allure
        scoop_cmd = ["scoop", "install", "allure"]
        result = subprocess.run(scoop_cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("Allure安装成功")
            return True
        else:
            logger.error(f"使用scoop安装Allure失败: {result.stderr}")
            
            # 尝试使用chocolatey安装
            choco_cmd = ["choco", "install", "allure", "-y"]
            result = subprocess.run(choco_cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                logger.info("使用chocolatey安装Allure成功")
                return True
            else:
                logger.error(f"使用chocolatey安装Allure也失败: {result.stderr}")
                return False
    except Exception as e:
        logger.error(f"安装Allure时出错: {e}")
        return False

def install_allure_linux_mac():
    """在Linux/Mac上安装Allure"""
    try:
        logger.info("开始安装Allure...")
        
        # 下载并安装Allure
        install_script = """
        curl -o allure-2.24.1.tgz -Ls https://repo.maven.apache.org/maven2/io/qameta/allure/allure-commandline/2.24.1/allure-commandline-2.24.1.tgz
        sudo tar -zxvf allure-2.24.1.tgz -C /opt/
        sudo ln -s /opt/allure-2.24.1/bin/allure /usr/local/bin/allure
        """
        
        result = subprocess.run(install_script, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            logger.info("Allure安装成功")
            return True
        else:
            logger.error(f"安装Allure失败: {result.stderr}")
            return False
    except Exception as e:
        logger.error(f"安装Allure时出错: {e}")
        return False

def main():
    """主函数"""
    logger.info("检查Allure安装状态...")
    
    if check_allure_installed():
        logger.info("Allure已正确安装")
        return True
    
    logger.info("Allure未安装，开始安装...")
    
    # 根据操作系统选择安装方法
    if sys.platform.startswith('win'):
        success = install_allure_windows()
    else:
        success = install_allure_linux_mac()
    
    if success:
        # 验证安装
        if check_allure_installed():
            logger.info("Allure安装验证成功")
            return True
        else:
            logger.error("Allure安装验证失败")
            return False
    else:
        logger.error("Allure安装失败")
        return False

if __name__ == "__main__":
    success = main()
    if not success:
        print("\n手动安装Allure的方法:")
        print("1. Windows: 使用scoop - scoop install allure")
        print("2. Windows: 使用chocolatey - choco install allure")
        print("3. Linux/Mac: 下载并解压到/opt目录")
        print("4. 或者访问: https://docs.qameta.io/allure/#_installing_a_commandline")
    
    sys.exit(0 if success else 1) 