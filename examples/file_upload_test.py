import pytest
import os
import json
from core.test_runner import test_runner
from core.http_client import http_client
from mock.mock_server import mock_server


class TestFileUpload:
    """文件上传接口测试"""
    
    def setup_method(self):
        """测试前置"""
        # 启动Mock服务器
        mock_server.start()
        
        # 设置Mock数据
        self._setup_mock_data()
        
        # 创建测试文件
        self._create_test_files()
    
    def teardown_method(self):
        """测试后置"""
        # 停止Mock服务器
        mock_server.stop()
        
        # 清理测试文件
        self._cleanup_test_files()
    
    def _setup_mock_data(self):
        """设置Mock数据"""
        # 文件上传Mock数据
        mock_server.add_mock_data(
            "POST /api/upload",
            {
                "code": 200,
                "message": "success",
                "data": {
                    "file_id": "file_123456",
                    "filename": "test.txt",
                    "size": 1024,
                    "url": "https://example.com/files/test.txt"
                }
            }
        )
        
        # 批量文件上传Mock数据
        mock_server.add_mock_data(
            "POST /api/upload/batch",
            {
                "code": 200,
                "message": "success",
                "data": {
                    "files": [
                        {
                            "file_id": "file_123456",
                            "filename": "test1.txt",
                            "size": 1024,
                            "url": "https://example.com/files/test1.txt"
                        },
                        {
                            "file_id": "file_789012",
                            "filename": "test2.jpg",
                            "size": 2048,
                            "url": "https://example.com/files/test2.jpg"
                        }
                    ],
                    "total": 2
                }
            }
        )
    
    def _create_test_files(self):
        """创建测试文件"""
        # 创建测试目录
        os.makedirs("test_files", exist_ok=True)
        
        # 创建文本文件
        with open("test_files/test.txt", "w", encoding="utf-8") as f:
            f.write("这是一个测试文件\n包含中文内容\n用于测试文件上传功能")
        
        # 创建图片文件（模拟）
        with open("test_files/test.jpg", "wb") as f:
            f.write(b"fake_jpeg_data")
        
        # 创建大文件（模拟）
        with open("test_files/large_file.txt", "w", encoding="utf-8") as f:
            f.write("大文件内容" * 1000)  # 创建较大的文件
    
    def _cleanup_test_files(self):
        """清理测试文件"""
        import shutil
        if os.path.exists("test_files"):
            shutil.rmtree("test_files")
    
    def test_01_upload_single_file(self):
        """测试单文件上传"""
        test_case = {
            "测试编号": "TC001",
            "测试用例名称": "单文件上传",
            "接口名称": "文件上传",
            "接口url": f"{mock_server.get_url()}/api/upload",
            "请求方法": "POST",
            "请求数据类型": "form",
            "请求参数": "",
            "数据库验证": "SELECT * FROM files WHERE filename = 'test.txt'",
            "关联接口": "",
            "提取变量": json.dumps({
                "file_id": "$.data.file_id",
                "file_url": "$.data.url"
            }),
            "响应时间(ms)": 5000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": {
                    "file_id": "file_123456",
                    "filename": "test.txt",
                    "size": 1024,
                    "url": "https://example.com/files/test.txt"
                }
            }),
            "执行结果": ""
        }
        
        # 使用文件上传功能
        file_path = "test_files/test.txt"
        response = http_client.upload_file(
            f"{mock_server.get_url()}/api/upload",
            file_path,
            "file"
        )
        
        # 验证响应
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["code"] == 200
        assert response_data["data"]["filename"] == "test.txt"
    
    def test_02_upload_image_file(self):
        """测试图片文件上传"""
        test_case = {
            "测试编号": "TC002",
            "测试用例名称": "图片文件上传",
            "接口名称": "图片上传",
            "接口url": f"{mock_server.get_url()}/api/upload",
            "请求方法": "POST",
            "请求数据类型": "form",
            "请求参数": "",
            "数据库验证": "SELECT * FROM files WHERE filename = 'test.jpg' AND file_type = 'image'",
            "关联接口": "",
            "提取变量": json.dumps({
                "image_id": "$.data.file_id",
                "image_url": "$.data.url"
            }),
            "响应时间(ms)": 3000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": {
                    "file_id": "file_123456",
                    "filename": "test.jpg",
                    "size": 2048,
                    "url": "https://example.com/files/test.jpg"
                }
            }),
            "执行结果": ""
        }
        
        # 上传图片文件
        file_path = "test_files/test.jpg"
        response = http_client.upload_file(
            f"{mock_server.get_url()}/api/upload",
            file_path,
            "file"
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["data"]["filename"] == "test.jpg"
    
    def test_03_upload_large_file(self):
        """测试大文件上传"""
        test_case = {
            "测试编号": "TC003",
            "测试用例名称": "大文件上传",
            "接口名称": "大文件上传",
            "接口url": f"{mock_server.get_url()}/api/upload",
            "请求方法": "POST",
            "请求数据类型": "form",
            "请求参数": "",
            "数据库验证": "SELECT * FROM files WHERE filename = 'large_file.txt' AND size > 1000",
            "关联接口": "",
            "提取变量": "",
            "响应时间(ms)": 10000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": {
                    "file_id": "file_123456",
                    "filename": "large_file.txt",
                    "size": 5000,
                    "url": "https://example.com/files/large_file.txt"
                }
            }),
            "执行结果": ""
        }
        
        # 上传大文件
        file_path = "test_files/large_file.txt"
        response = http_client.upload_file(
            f"{mock_server.get_url()}/api/upload",
            file_path,
            "file"
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["data"]["filename"] == "large_file.txt"
    
    def test_04_upload_with_metadata(self):
        """测试带元数据的文件上传"""
        test_case = {
            "测试编号": "TC004",
            "测试用例名称": "带元数据文件上传",
            "接口名称": "文件上传",
            "接口url": f"{mock_server.get_url()}/api/upload",
            "请求方法": "POST",
            "请求数据类型": "form",
            "请求参数": json.dumps({
                "category": "document",
                "description": "测试文档",
                "tags": "test,document"
            }),
            "数据库验证": "SELECT * FROM files WHERE category = 'document' AND description = '测试文档'",
            "关联接口": "",
            "提取变量": json.dumps({
                "file_id": "$.data.file_id"
            }),
            "响应时间(ms)": 3000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": {
                    "file_id": "file_123456",
                    "filename": "test.txt",
                    "category": "document",
                    "description": "测试文档"
                }
            }),
            "执行结果": ""
        }
        
        # 上传带元数据的文件
        file_path = "test_files/test.txt"
        with open(file_path, "rb") as f:
            files = {"file": f}
            data = {
                "category": "document",
                "description": "测试文档",
                "tags": "test,document"
            }
            response = http_client.post(
                f"{mock_server.get_url()}/api/upload",
                data=data,
                files=files
            )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["data"]["category"] == "document"
    
    def test_05_batch_upload(self):
        """测试批量文件上传"""
        test_case = {
            "测试编号": "TC005",
            "测试用例名称": "批量文件上传",
            "接口名称": "批量上传",
            "接口url": f"{mock_server.get_url()}/api/upload/batch",
            "请求方法": "POST",
            "请求数据类型": "form",
            "请求参数": "",
            "数据库验证": "SELECT COUNT(*) as count FROM files WHERE file_id IN ('file_123456', 'file_789012')",
            "关联接口": "",
            "提取变量": json.dumps({
                "total_files": "$.data.total",
                "file_ids": "$.data.files[*].file_id"
            }),
            "响应时间(ms)": 8000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": {
                    "files": [
                        {
                            "file_id": "file_123456",
                            "filename": "test1.txt",
                            "size": 1024
                        },
                        {
                            "file_id": "file_789012",
                            "filename": "test2.jpg",
                            "size": 2048
                        }
                    ],
                    "total": 2
                }
            }),
            "执行结果": ""
        }
        
        # 批量上传文件
        file_paths = ["test_files/test.txt", "test_files/test.jpg"]
        files = []
        for file_path in file_paths:
            files.append(("files", open(file_path, "rb")))
        
        response = http_client.post(
            f"{mock_server.get_url()}/api/upload/batch",
            files=files
        )
        
        assert response.status_code == 200
        response_data = response.json()
        assert response_data["data"]["total"] == 2
        assert len(response_data["data"]["files"]) == 2
    
    def test_06_upload_with_custom_headers(self):
        """测试自定义请求头的文件上传"""
        test_case = {
            "测试编号": "TC006",
            "测试用例名称": "自定义请求头文件上传",
            "接口名称": "文件上传",
            "接口url": f"{mock_server.get_url()}/api/upload",
            "请求方法": "POST",
            "请求数据类型": "form",
            "请求参数": "",
            "数据库验证": "",
            "关联接口": "",
            "提取变量": "",
            "响应时间(ms)": 3000,
            "预期结果": "",
            "执行结果": ""
        }
        
        # 设置自定义请求头
        headers = {
            "X-Upload-Source": "test_automation",
            "X-File-Type": "document",
            "Authorization": "Bearer custom_token"
        }
        
        file_path = "test_files/test.txt"
        response = http_client.upload_file(
            f"{mock_server.get_url()}/api/upload",
            file_path,
            "file",
            headers=headers
        )
        
        assert response.status_code == 200
    
    @pytest.mark.asyncio
    async def test_07_async_file_upload(self):
        """异步文件上传测试"""
        test_cases = [
            {
                "测试编号": "TC007",
                "测试用例名称": "异步文件上传1",
                "接口名称": "文件上传",
                "接口url": f"{mock_server.get_url()}/api/upload",
                "请求方法": "POST",
                "请求数据类型": "form",
                "请求参数": "",
                "数据库验证": "",
                "关联接口": "",
                "提取变量": "",
                "响应时间(ms)": 3000,
                "预期结果": "",
                "执行结果": ""
            },
            {
                "测试编号": "TC008",
                "测试用例名称": "异步文件上传2",
                "接口名称": "文件上传",
                "接口url": f"{mock_server.get_url()}/api/upload",
                "请求方法": "POST",
                "请求数据类型": "form",
                "请求参数": "",
                "数据库验证": "",
                "关联接口": "",
                "提取变量": "",
                "响应时间(ms)": 3000,
                "预期结果": "",
                "执行结果": ""
            }
        ]
        
        results = test_runner.run_async_tests(test_cases)
        
        for result in results:
            assert result["success"] == True
            assert result["status_code"] == 200


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"]) 