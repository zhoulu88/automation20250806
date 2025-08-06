@echo off
chcp 65001 >nul
echo 🔍 启动Allure报告查看工具...
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未找到Python，请先安装Python
    pause
    exit /b 1
)

REM 运行Python脚本
python view_allure_report.py

pause 