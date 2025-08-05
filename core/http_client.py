import requests
import time
import json
import os
from typing import Dict, Any, Optional, Union
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry
from utils.logger import logger
from utils.config_manager import config_manager


class HttpClient:
    """HTTP客户端"""
    
    def __init__(self, env_type: str = "web"):
        self.env_type = env_type
        self.session = requests.Session()
        self.base_url = ""
        self.headers = {}
        self.token = None
        self._setup_session()
    
    def _setup_session(self):
        """设置会话"""
        # 获取环境配置
        env_config = config_manager.get_environment_config(self.env_type)
        self.base_url = env_config.get("base_url", "")
        self.headers = env_config.get("headers", {})
        
        # 设置重试策略
        retry_config = config_manager.get_retry_config()
        retry_strategy = Retry(
            total=retry_config.get("max_attempts", 3),
            backoff_factor=retry_config.get("delay", 1),
            status_forcelist=[500, 502, 503, 504]
        )
        
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
    
    def set_token(self, token: str):
        """设置认证token"""
        self.token = token
        if token:
            self.headers["Authorization"] = f"Bearer {token}"
    
    def set_headers(self, headers: Dict[str, str]):
        """设置请求头"""
        self.headers.update(headers)
    
    def _prepare_url(self, url: str) -> str:
        """准备完整URL"""
        if url.startswith(('http://', 'https://')):
            return url
        return f"{self.base_url}{url}"
    
    def _prepare_data(self, data: Any, data_type: str = "json") -> Union[Dict, str]:
        """准备请求数据"""
        if isinstance(data, str):
            try:
                return json.loads(data)
            except json.JSONDecodeError:
                return data
        return data
    
    def _log_request(self, method: str, url: str, data: Any, headers: Dict[str, str]):
        """记录请求日志"""
        logger.info(f"接口名称: {method.upper()}")
        logger.info(f"接口url: {url}")
        logger.info(f"接口参数: {data}")
        logger.info(f"请求头: {headers}")
    
    def _log_response(self, response: requests.Response, response_time: float, retry_count: int):
        """记录响应日志"""
        logger.info(f"接口响应时间: {response_time:.2f}秒")
        logger.info(f"重试次数: {retry_count}次")
        logger.info(f"响应状态码: {response.status_code}")
        logger.info(f"响应内容: {response.text[:500]}...")
    
    def request(
        self,
        method: str,
        url: str,
        data: Any = None,
        headers: Dict[str, str] = None,
        files: Dict[str, Any] = None,
        timeout: int = 30
    ) -> requests.Response:
        """发送HTTP请求"""
        full_url = self._prepare_url(url)
        request_headers = self.headers.copy()
        if headers:
            request_headers.update(headers)
        
        # 记录请求开始时间
        start_time = time.time()
        retry_count = 0
        
        while retry_count < 3:
            try:
                self._log_request(method, full_url, data, request_headers)
                
                response = self.session.request(
                    method=method,
                    url=full_url,
                    json=data if method.upper() in ['POST', 'PUT', 'PATCH'] else None,
                    params=data if method.upper() == 'GET' else None,
                    headers=request_headers,
                    files=files,
                    timeout=timeout
                )
                
                response_time = time.time() - start_time
                self._log_response(response, response_time, retry_count)
                
                return response
                
            except requests.exceptions.RequestException as e:
                retry_count += 1
                logger.warning(f"请求失败，重试第{retry_count}次: {e}")
                if retry_count >= 3:
                    logger.error(f"请求最终失败: {e}")
                    raise
    
    def get(self, url: str, params: Any = None, **kwargs) -> requests.Response:
        """GET请求"""
        return self.request("GET", url, data=params, **kwargs)
    
    def post(self, url: str, data: Any = None, **kwargs) -> requests.Response:
        """POST请求"""
        return self.request("POST", url, data=data, **kwargs)
    
    def put(self, url: str, data: Any = None, **kwargs) -> requests.Response:
        """PUT请求"""
        return self.request("PUT", url, data=data, **kwargs)
    
    def delete(self, url: str, **kwargs) -> requests.Response:
        """DELETE请求"""
        return self.request("DELETE", url, **kwargs)
    
    def upload_file(self, url: str, file_path: str, field_name: str = "file", **kwargs) -> requests.Response:
        """上传文件"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"文件不存在: {file_path}")
        
        with open(file_path, 'rb') as f:
            files = {field_name: f}
            return self.post(url, files=files, **kwargs)
    
    def download_file(self, url: str, save_path: str) -> bool:
        """下载文件"""
        try:
            response = self.get(url, stream=True)
            response.raise_for_status()
            
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            with open(save_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            logger.info(f"文件下载成功: {save_path}")
            return True
        except Exception as e:
            logger.error(f"文件下载失败: {e}")
            return False


# 全局HTTP客户端实例
http_client = HttpClient() 