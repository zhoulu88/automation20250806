import pytest
import json
from core.test_runner import test_runner
from core.http_client import http_client
from core.validator import validator
from mock.mock_server import mock_server


class TestUserManagement:
    """用户管理接口测试"""
    
    def setup_method(self):
        """测试前置"""
        # 启动Mock服务器
        mock_server.start()
        
        # 设置Mock数据
        self._setup_mock_data()
        
        # 设置认证token（模拟）
        http_client.set_token("mock_token_123")
    
    def teardown_method(self):
        """测试后置"""
        # 停止Mock服务器
        mock_server.stop()
    
    def _setup_mock_data(self):
        """设置Mock数据"""
        # 用户列表Mock数据
        mock_server.add_mock_data(
            "GET /api/users",
            {
                "code": 200,
                "message": "success",
                "data": {
                    "users": [
                        {"id": 1, "name": "张三", "email": "zhangsan@example.com"},
                        {"id": 2, "name": "李四", "email": "lisi@example.com"}
                    ],
                    "total": 2
                }
            }
        )
        
        # 创建用户Mock数据
        mock_server.add_mock_data(
            "POST /api/users",
            {
                "code": 200,
                "message": "success",
                "data": {
                    "id": 3,
                    "name": "王五",
                    "email": "wangwu@example.com",
                    "created_at": "2024-01-01T10:00:00Z"
                }
            }
        )
        
        # 获取用户详情Mock数据
        mock_server.add_mock_data(
            "GET /api/users/3",
            {
                "code": 200,
                "message": "success",
                "data": {
                    "id": 3,
                    "name": "王五",
                    "email": "wangwu@example.com",
                    "created_at": "2024-01-01T10:00:00Z"
                }
            }
        )
        
        # 更新用户Mock数据
        mock_server.add_mock_data(
            "PUT /api/users/3",
            {
                "code": 200,
                "message": "success",
                "data": {
                    "id": 3,
                    "name": "王五(已更新)",
                    "email": "wangwu_updated@example.com",
                    "updated_at": "2024-01-01T11:00:00Z"
                }
            }
        )
        
        # 删除用户Mock数据
        mock_server.add_mock_data(
            "DELETE /api/users/3",
            {
                "code": 200,
                "message": "success",
                "data": None
            }
        )
    
    def test_01_get_user_list(self):
        """测试获取用户列表"""
        test_case = {
            "测试编号": "TC001",
            "测试用例名称": "获取用户列表",
            "接口名称": "获取用户列表",
            "接口url": f"{mock_server.get_url()}/api/users",
            "请求方法": "GET",
            "请求数据类型": "json",
            "请求参数": "",
            "数据库验证": "SELECT COUNT(*) as count FROM users",
            "关联接口": "",
            "提取变量": "",
            "响应时间(ms)": 1000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": {
                    "users": [
                        {"id": 1, "name": "张三", "email": "zhangsan@example.com"},
                        {"id": 2, "name": "李四", "email": "lisi@example.com"}
                    ],
                    "total": 2
                }
            }),
            "执行结果": ""
        }
        
        result = test_runner.run_test_case(test_case)
        assert result["success"] == True
        assert result["status_code"] == 200
    
    def test_02_create_user(self):
        """测试创建用户"""
        test_case = {
            "测试编号": "TC002",
            "测试用例名称": "创建用户",
            "接口名称": "创建用户",
            "接口url": f"{mock_server.get_url()}/api/users",
            "请求方法": "POST",
            "请求数据类型": "json",
            "请求参数": json.dumps({
                "name": "王五",
                "email": "wangwu@example.com",
                "password": "123456"
            }),
            "数据库验证": "SELECT * FROM users WHERE email = 'wangwu@example.com'",
            "关联接口": "",
            "提取变量": json.dumps({
                "user_id": "$.data.id",
                "user_name": "$.data.name"
            }),
            "响应时间(ms)": 1000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": {
                    "id": 3,
                    "name": "王五",
                    "email": "wangwu@example.com"
                }
            }),
            "执行结果": ""
        }
        
        result = test_runner.run_test_case(test_case)
        assert result["success"] == True
        assert result["status_code"] == 200
        
        # 验证变量提取
        user_id = validator.get_extracted_var("user_id")
        user_name = validator.get_extracted_var("user_name")
        assert user_id == "3"
        assert user_name == "王五"
    
    def test_03_get_user_detail(self):
        """测试获取用户详情（接口关联）"""
        # 使用上一个测试提取的用户ID
        user_id = validator.get_extracted_var("user_id")
        assert user_id is not None
        
        test_case = {
            "测试编号": "TC003",
            "测试用例名称": "获取用户详情",
            "接口名称": "获取用户详情",
            "接口url": f"{mock_server.get_url()}/api/users/${{user_id}}",
            "请求方法": "GET",
            "请求数据类型": "json",
            "请求参数": "",
            "数据库验证": "SELECT * FROM users WHERE id = ${{user_id}}",
            "关联接口": "TC002",
            "提取变量": "",
            "响应时间(ms)": 1000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": {
                    "id": 3,
                    "name": "王五",
                    "email": "wangwu@example.com"
                }
            }),
            "执行结果": ""
        }
        
        result = test_runner.run_test_case(test_case)
        assert result["success"] == True
        assert result["status_code"] == 200
    
    def test_04_update_user(self):
        """测试更新用户（接口关联）"""
        user_id = validator.get_extracted_var("user_id")
        assert user_id is not None
        
        test_case = {
            "测试编号": "TC004",
            "测试用例名称": "更新用户",
            "接口名称": "更新用户",
            "接口url": f"{mock_server.get_url()}/api/users/${{user_id}}",
            "请求方法": "PUT",
            "请求数据类型": "json",
            "请求参数": json.dumps({
                "name": "王五(已更新)",
                "email": "wangwu_updated@example.com"
            }),
            "数据库验证": "SELECT * FROM users WHERE id = ${{user_id}} AND name = '王五(已更新)'",
            "关联接口": "TC003",
            "提取变量": "",
            "响应时间(ms)": 1000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": {
                    "id": 3,
                    "name": "王五(已更新)",
                    "email": "wangwu_updated@example.com"
                }
            }),
            "执行结果": ""
        }
        
        result = test_runner.run_test_case(test_case)
        assert result["success"] == True
        assert result["status_code"] == 200
    
    def test_05_delete_user(self):
        """测试删除用户（接口关联）"""
        user_id = validator.get_extracted_var("user_id")
        assert user_id is not None
        
        test_case = {
            "测试编号": "TC005",
            "测试用例名称": "删除用户",
            "接口名称": "删除用户",
            "接口url": f"{mock_server.get_url()}/api/users/${{user_id}}",
            "请求方法": "DELETE",
            "请求数据类型": "json",
            "请求参数": "",
            "数据库验证": "SELECT COUNT(*) as count FROM users WHERE id = ${{user_id}}",
            "关联接口": "TC004",
            "提取变量": "",
            "响应时间(ms)": 1000,
            "预期结果": json.dumps({
                "code": 200,
                "message": "success",
                "data": None
            }),
            "执行结果": ""
        }
        
        result = test_runner.run_test_case(test_case)
        assert result["success"] == True
        assert result["status_code"] == 200
    
    @pytest.mark.asyncio
    async def test_06_async_user_operations(self):
        """异步测试用户操作"""
        test_cases = [
            {
                "测试编号": "TC006",
                "测试用例名称": "异步获取用户列表",
                "接口名称": "获取用户列表",
                "接口url": f"{mock_server.get_url()}/api/users",
                "请求方法": "GET",
                "请求数据类型": "json",
                "请求参数": "",
                "数据库验证": "",
                "关联接口": "",
                "提取变量": "",
                "响应时间(ms)": 1000,
                "预期结果": "",
                "执行结果": ""
            },
            {
                "测试编号": "TC007",
                "测试用例名称": "异步创建用户",
                "接口名称": "创建用户",
                "接口url": f"{mock_server.get_url()}/api/users",
                "请求方法": "POST",
                "请求数据类型": "json",
                "请求参数": json.dumps({
                    "name": "异步用户",
                    "email": "async@example.com"
                }),
                "数据库验证": "",
                "关联接口": "",
                "提取变量": "",
                "响应时间(ms)": 1000,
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