import os
import sys
from loguru import logger
from utils.config_manager import config_manager


class LoggerManager:
    """日志管理器"""
    
    def __init__(self):
        self._setup_logger()
    
    def _setup_logger(self):
        """设置日志配置"""
        # 移除默认的日志处理器
        logger.remove()
        
        # 获取日志配置
        log_config = config_manager.get_logging_config()
        log_level = log_config.get("level", "INFO")
        log_format = log_config.get("format", "{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}")
        log_file = log_config.get("file", "logs/test.log")
        
        # 确保日志目录存在
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
        # 添加控制台日志处理器
        logger.add(
            sys.stdout,
            format=log_format,
            level=log_level,
            colorize=True
        )
        
        # 添加文件日志处理器
        logger.add(
            log_file,
            format=log_format,
            level=log_level,
            rotation="10 MB",
            retention="7 days",
            encoding="utf-8"
        )
    
    def get_logger(self):
        """获取logger实例"""
        return logger


# 全局日志管理器实例
log_manager = LoggerManager()
logger = log_manager.get_logger() 