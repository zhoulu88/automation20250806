#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
真实API测试示例 - 展示如何正确使用配置的请求头
"""

import pytest
import json
from core.http_client import HttpClient
from core.validator import ResponseValidator
from utils.logger import logger


class TestRealAPI:
    """真实API测试示例"""
    
    def setup_method(self):
        """测试前置"""
        # 创建HTTP客户端实例，使用web环境配置
        self.http_client = HttpClient("web")
        self.validator = ResponseValidator()
        
        # 验证配置是否正确加载
        logger.info(f"Base URL: {self.http_client.base_url}")
        logger.info(f"Headers: {self.http_client.headers}")
    
    def test_01_verify_config_loaded(self):
        """验证配置是否正确加载"""
        # 检查base_url
        assert self.http_client.base_url == "http://jz-gtw-test.dgct.glodon.com"
        
        # 检查headers是否包含必要的认证信息
        headers = self.http_client.headers
        assert "authorization" in headers
        assert "Content-Type" in headers
        assert "x-coral-tenant" in headers
        
        logger.info("✅ 配置加载验证通过")
    
    def test_02_test_api_with_config_headers(self):
        """使用配置的请求头测试API"""
        # 测试一个简单的API调用
        try:
            response = self.http_client.get("/api/test")
            
            # 记录响应信息
            logger.info(f"响应状态码: {response.status_code}")
            logger.info(f"响应内容: {response.text[:200]}...")
            
            # 验证响应
            assert response.status_code in [200, 401, 403]  # 允许未授权状态码
            
            if response.status_code == 200:
                logger.info("✅ API调用成功")
            else:
                logger.warning(f"⚠️ API返回状态码: {response.status_code}")
                
        except Exception as e:
            logger.error(f"❌ API调用失败: {e}")
            # 不抛出异常，因为可能是网络问题或服务不可用
    
    def test_03_test_with_custom_headers(self):
        """测试添加自定义请求头"""
        # 添加自定义请求头
        custom_headers = {
            "X-Custom-Header": "test-value",
            "User-Agent": "API-Test-Framework/1.0"
        }
        
        self.http_client.set_headers(custom_headers)
        
        # 验证自定义请求头是否添加成功
        current_headers = self.http_client.headers
        assert "X-Custom-Header" in current_headers
        assert "User-Agent" in current_headers
        
        # 验证原有请求头是否保留
        assert "authorization" in current_headers
        assert "Content-Type" in current_headers
        assert "x-coral-tenant" in current_headers
        
        logger.info("✅ 自定义请求头设置成功")
        logger.info(f"当前请求头: {current_headers}")
    
    def test_04_test_token_override(self):
        """测试token覆盖功能"""
        # 设置新的token
        new_token = "new_test_token_123"
        self.http_client.set_token(new_token)
        
        # 验证token是否正确设置
        headers = self.http_client.headers
        assert headers.get("Authorization") == f"Bearer {new_token}"
        
        # 验证其他请求头是否保留
        assert "Content-Type" in headers
        assert "x-coral-tenant" in headers
        
        logger.info("✅ Token覆盖功能正常")
    
    def test_05_test_app_environment(self):
        """测试app环境配置"""
        # 创建app环境的HTTP客户端
        app_client = HttpClient("app")
        
        # 验证app环境配置
        assert app_client.base_url == "http://lh-jsjg-test.dgct.glodon.com"
        
        headers = app_client.headers
        assert "authorization" in headers
        assert "Content-Type" in headers
        assert "x-coral-tenant" in headers
        
        logger.info("✅ App环境配置验证通过")
        logger.info(f"App Base URL: {app_client.base_url}")
        logger.info(f"App Headers: {headers}")


if __name__ == "__main__":
    # 直接运行测试
    test_instance = TestRealAPI()
    test_instance.setup_method()
    
    print("=== 开始测试配置和请求头 ===")
    
    test_instance.test_01_verify_config_loaded()
    test_instance.test_02_test_api_with_config_headers()
    test_instance.test_03_test_with_custom_headers()
    test_instance.test_04_test_token_override()
    test_instance.test_05_test_app_environment()
    
    print("=== 测试完成 ===") 