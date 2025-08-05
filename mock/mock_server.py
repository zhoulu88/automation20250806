from flask import Flask, request, jsonify
import json
import threading
import time
from typing import Dict, Any, Optional
from utils.logger import logger


class MockServer:
    """Mock服务器"""
    
    def __init__(self, port: int = 8080):
        self.app = Flask(__name__)
        self.port = port
        self.mock_data = {}
        self.server_thread = None
        self.server_running = False
        
        self._setup_routes()
    
    def _setup_routes(self):
        """设置路由"""
        
        @self.app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE'])
        def mock_endpoint(path):
            """通用Mock端点"""
            method = request.method
            endpoint = f"{method} /{path}"
            
            logger.info(f"Mock请求: {endpoint}")
            logger.info(f"请求参数: {request.args}")
            logger.info(f"请求体: {request.get_json()}")
            
            # 查找匹配的Mock数据
            response_data = self._get_mock_response(endpoint, request)
            
            if response_data:
                status_code = response_data.get("status_code", 200)
                response_body = response_data.get("response", {})
                delay = response_data.get("delay", 0)
                
                if delay > 0:
                    time.sleep(delay)
                
                logger.info(f"Mock响应: {status_code} - {response_body}")
                return jsonify(response_body), status_code
            else:
                logger.warning(f"未找到Mock数据: {endpoint}")
                return jsonify({"error": "Mock数据未配置"}), 404
        
        @self.app.route('/mock/config', methods=['POST'])
        def set_mock_config():
            """设置Mock配置"""
            try:
                data = request.get_json()
                endpoint = data.get("endpoint")
                response = data.get("response", {})
                status_code = data.get("status_code", 200)
                delay = data.get("delay", 0)
                
                self.mock_data[endpoint] = {
                    "response": response,
                    "status_code": status_code,
                    "delay": delay
                }
                
                logger.info(f"Mock配置设置成功: {endpoint}")
                return jsonify({"success": True, "message": "Mock配置设置成功"})
            except Exception as e:
                logger.error(f"Mock配置设置失败: {e}")
                return jsonify({"success": False, "message": str(e)}), 500
        
        @self.app.route('/mock/config', methods=['GET'])
        def get_mock_config():
            """获取Mock配置"""
            return jsonify(self.mock_data)
        
        @self.app.route('/mock/config', methods=['DELETE'])
        def clear_mock_config():
            """清除Mock配置"""
            self.mock_data.clear()
            logger.info("Mock配置已清除")
            return jsonify({"success": True, "message": "Mock配置已清除"})
    
    def _get_mock_response(self, endpoint: str, request_obj) -> Optional[Dict[str, Any]]:
        """获取Mock响应"""
        # 精确匹配
        if endpoint in self.mock_data:
            return self.mock_data[endpoint]
        
        # 模糊匹配（支持路径参数）
        for key, value in self.mock_data.items():
            if self._match_endpoint(endpoint, key):
                return value
        
        return None
    
    def _match_endpoint(self, actual: str, pattern: str) -> bool:
        """匹配端点"""
        # 简单的路径匹配，支持通配符
        if pattern.endswith("*"):
            return actual.startswith(pattern[:-1])
        return actual == pattern
    
    def add_mock_data(self, endpoint: str, response: Dict[str, Any], 
                      status_code: int = 200, delay: int = 0):
        """添加Mock数据"""
        self.mock_data[endpoint] = {
            "response": response,
            "status_code": status_code,
            "delay": delay
        }
        logger.info(f"Mock数据添加成功: {endpoint}")
    
    def remove_mock_data(self, endpoint: str):
        """移除Mock数据"""
        if endpoint in self.mock_data:
            del self.mock_data[endpoint]
            logger.info(f"Mock数据移除成功: {endpoint}")
    
    def clear_mock_data(self):
        """清除所有Mock数据"""
        self.mock_data.clear()
        logger.info("所有Mock数据已清除")
    
    def start(self):
        """启动Mock服务器"""
        if self.server_running:
            logger.warning("Mock服务器已在运行")
            return
        
        def run_server():
            self.app.run(host='0.0.0.0', port=self.port, debug=False)
        
        self.server_thread = threading.Thread(target=run_server, daemon=True)
        self.server_thread.start()
        self.server_running = True
        logger.info(f"Mock服务器启动成功: http://localhost:{self.port}")
    
    def stop(self):
        """停止Mock服务器"""
        self.server_running = False
        logger.info("Mock服务器已停止")
    
    def get_url(self) -> str:
        """获取Mock服务器URL"""
        return f"http://localhost:{self.port}"


# 全局Mock服务器实例
mock_server = MockServer() 