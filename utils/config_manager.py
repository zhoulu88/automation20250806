import os
import yaml
from typing import Dict, Any
from loguru import logger


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            logger.info(f"配置文件加载成功: {self.config_path}")
            return config
        except Exception as e:
            logger.error(f"配置文件加载失败: {e}")
            return {}
    
    def get_database_config(self, db_type: str = "mysql") -> Dict[str, Any]:
        """获取数据库配置"""
        return self.config.get("database", {}).get(db_type, {})
    
    def get_email_config(self) -> Dict[str, Any]:
        """获取邮件配置"""
        return self.config.get("email", {})
    
    def get_wechat_config(self) -> Dict[str, Any]:
        """获取企业微信配置"""
        return self.config.get("wechat", {})
    
    def get_dingtalk_config(self) -> Dict[str, Any]:
        """获取钉钉配置"""
        return self.config.get("dingtalk", {})
    
    def get_environment_config(self, env_type: str = "web") -> Dict[str, Any]:
        """获取环境配置"""
        return self.config.get("environments", {}).get(env_type, {})
    
    def get_mock_config(self) -> Dict[str, Any]:
        """获取Mock配置"""
        return self.config.get("mock", {})
    
    def get_retry_config(self) -> Dict[str, Any]:
        """获取重试配置"""
        return self.config.get("retry", {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        return self.config.get("logging", {})


# 全局配置管理器实例
config_manager = ConfigManager() 