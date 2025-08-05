import asyncio
import json
import time
from typing import Dict, Any, List, Optional
from utils.logger import logger
from utils.excel_manager import ExcelManager
from core.http_client import http_client
from core.validator import validator
from utils.database import db_manager
from utils.notification import notification_manager


class TestRunner:
    """测试运行器"""
    
    def __init__(self):
        self.test_results = []
        self.current_test_case = None
    
    def run_test_case(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """运行单个测试用例"""
        self.current_test_case = test_case
        test_id = test_case.get("测试编号", "未知")
        test_name = test_case.get("测试用例名称", "未知")
        
        logger.info(f"开始执行测试用例: {test_id} - {test_name}")
        
        try:
            # 执行测试
            result = self._execute_test_case(test_case)
            
            # 记录结果
            self.test_results.append(result)
            
            # 打印结果
            self._print_test_result(result)
            
            return result
            
        except Exception as e:
            logger.error(f"测试用例执行异常: {e}")
            result = {
                "test_id": test_id,
                "test_name": test_name,
                "success": False,
                "error": str(e),
                "response_time": 0,
                "retry_count": 0
            }
            self.test_results.append(result)
            return result
    
    def _execute_test_case(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """执行测试用例"""
        test_id = test_case.get("测试编号", "未知")
        test_name = test_case.get("测试用例名称", "未知")
        interface_name = test_case.get("接口名称", "未知")
        url = test_case.get("接口url", "")
        method = test_case.get("请求方法", "GET")
        data_type = test_case.get("请求数据类型", "json")
        params = test_case.get("请求参数", "")
        db_validation = test_case.get("数据库验证", "")
        extract_vars = test_case.get("提取变量", "")
        expected_result = test_case.get("预期结果", "")
        
        # 替换变量
        logger.info(f"变量替换前的URL: {url}")
        logger.info(f"变量替换前的参数: {params}")
        url = validator.replace_variables(url)
        params = validator.replace_variables(params)
        logger.info(f"变量替换后的URL: {url}")
        logger.info(f"变量替换后的参数: {params}")
        
        # 解析参数
        request_data = self._parse_params(params, data_type)
        
        # 记录开始时间
        start_time = time.time()
        retry_count = 0
        
        # 发送请求
        try:
            if method.upper() == "GET":
                response = http_client.get(url, params=request_data)
            elif method.upper() == "POST":
                response = http_client.post(url, data=request_data)
            elif method.upper() == "PUT":
                response = http_client.put(url, data=request_data)
            elif method.upper() == "DELETE":
                response = http_client.delete(url)
            else:
                raise ValueError(f"不支持的请求方法: {method}")
            
            response_time = time.time() - start_time
            
            # 验证响应
            validation_result = self._validate_response(response, expected_result)
            
            # 数据库验证
            db_result = self._validate_database(db_validation)
            
            # 提取变量
            if extract_vars:
                self._extract_variables(response, extract_vars)
            
            # 判断测试结果
            success = (
                validation_result["success"] and 
                db_result["success"] and 
                response.status_code == 200
            )
            
            return {
                "test_id": test_id,
                "test_name": test_name,
                "interface_name": interface_name,
                "url": url,
                "method": method,
                "params": request_data,
                "response_time": response_time,
                "retry_count": retry_count,
                "status_code": response.status_code,
                "response_data": response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text,
                "validation_result": validation_result,
                "db_result": db_result,
                "success": success,
                "error": None
            }
            
        except Exception as e:
            response_time = time.time() - start_time
            logger.error(f"请求执行失败: {e}")
            
            return {
                "test_id": test_id,
                "test_name": test_name,
                "interface_name": interface_name,
                "url": url,
                "method": method,
                "params": request_data,
                "response_time": response_time,
                "retry_count": retry_count,
                "status_code": None,
                "response_data": None,
                "validation_result": {"success": False, "message": str(e)},
                "db_result": {"success": False, "message": str(e)},
                "success": False,
                "error": str(e)
            }
    
    def _parse_params(self, params: str, data_type: str) -> Any:
        """解析请求参数"""
        if not params:
            return None
        
        try:
            if data_type.lower() == "json":
                return json.loads(params)
            elif data_type.lower() == "form":
                # 解析表单数据
                result = {}
                for item in params.split("&"):
                    if "=" in item:
                        key, value = item.split("=", 1)
                        result[key] = value
                return result
            else:
                return params
        except Exception as e:
            logger.error(f"参数解析失败: {e}")
            return params
    
    def _validate_response(self, response: Any, expected_result: str) -> Dict[str, Any]:
        """验证响应"""
        if not expected_result:
            return {"success": True, "message": "无需验证"}
        
        try:
            expected_data = json.loads(expected_result)
            response_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text
            
            # 添加调试日志
            logger.info(f"实际响应数据: {response_data}")
            logger.info(f"期望响应数据: {expected_data}")
            
            return validator.validate_response(response_data, expected_data)
        except Exception as e:
            logger.error(f"响应验证失败: {e}")
            return {"success": False, "message": str(e)}
    
    def _validate_database(self, db_validation: str) -> Dict[str, Any]:
        """验证数据库"""
        if not db_validation:
            return {"success": True, "message": "无需数据库验证"}
        
        try:
            # 这里可以根据需要解析数据库验证规则
            return validator.validate_database(db_validation, None)
        except Exception as e:
            logger.error(f"数据库验证失败: {e}")
            return {"success": False, "message": str(e)}
    
    def _extract_variables(self, response: Any, extract_vars: str):
        """提取变量"""
        if not extract_vars:
            return
        
        try:
            # 解析提取规则
            rules = json.loads(extract_vars)
            response_data = response.json() if response.headers.get("content-type", "").startswith("application/json") else response.text
            
            for var_name, extract_rule in rules.items():
                value = validator.extract_variable(response_data, extract_rule)
                if value:
                    validator.set_extracted_var(var_name, value)
        except Exception as e:
            logger.error(f"变量提取失败: {e}")
    
    def _print_test_result(self, result: Dict[str, Any]):
        """打印测试结果"""
        print(f"\n{'='*60}")
        print(f"接口名称: {result.get('interface_name', '未知')}")
        print(f"接口检查点: {result.get('test_name', '未知')}")
        print(f"接口url: {result.get('url', '未知')}")
        print(f"接口参数: {result.get('params', '无')}")
        print(f"接口响应时间: {result.get('response_time', 0):.2f}秒")
        print(f"重试次数: {result.get('retry_count', 0)}次")
        print(f"数据库验证: {'正确' if result.get('db_result', {}).get('success') else '错误'}")
        print(f"测试结果: {'通过' if result.get('success') else '失败'}")
        print(f"{'='*60}\n")
    
    def run_from_excel(self, excel_file: str) -> List[Dict[str, Any]]:
        """从Excel文件运行测试"""
        logger.info(f"开始从Excel文件运行测试: {excel_file}")
        
        excel_manager = ExcelManager(excel_file)
        if not excel_manager.load_workbook():
            logger.error("Excel文件加载失败")
            return []
        
        if not excel_manager.get_worksheet():
            logger.error("工作表获取失败")
            return []
        
        test_cases = excel_manager.read_test_cases()
        logger.info(f"读取到 {len(test_cases)} 条测试用例")
        
        results = []
        for i, test_case in enumerate(test_cases, 2):  # 从第2行开始（第1行是表头）
            result = self.run_test_case(test_case)
            results.append(result)
            
            # 更新Excel中的执行结果
            excel_manager.write_result(i, "执行结果", "通过" if result["success"] else "失败")
            excel_manager.write_result(i, "响应时间(ms)", f"{result['response_time']*1000:.0f}")
        
        excel_manager.save_workbook()
        logger.info("测试执行完成，结果已保存到Excel文件")
        
        return results
    
    async def run_async_test_case(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """异步运行测试用例"""
        # 在异步环境中运行同步代码
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.run_test_case, test_case)
    
    def run_async_tests(self, test_cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """异步运行多个测试用例"""
        async def run_all():
            tasks = [self.run_async_test_case(test_case) for test_case in test_cases]
            return await asyncio.gather(*tasks)
        
        return asyncio.run(run_all())
    
    def generate_report(self) -> Dict[str, Any]:
        """生成测试报告"""
        total_count = len(self.test_results)
        success_count = sum(1 for result in self.test_results if result["success"])
        fail_count = total_count - success_count
        
        success_rate = (success_count / total_count * 100) if total_count > 0 else 0
        
        report = {
            "total_count": total_count,
            "success_count": success_count,
            "fail_count": fail_count,
            "success_rate": f"{success_rate:.2f}%",
            "results": self.test_results
        }
        
        logger.info(f"测试报告: 总数{total_count}, 成功{success_count}, 失败{fail_count}, 成功率{success_rate:.2f}%")
        
        return report
    
    def send_notification(self, report: Dict[str, Any]):
        """发送通知"""
        title = "接口自动化测试报告"
        content = f"""
测试总数: {report['total_count']}
成功数量: {report['success_count']}
失败数量: {report['fail_count']}
成功率: {report['success_rate']}
        """
        
        notification_manager.send_notification(title, content)


# 全局测试运行器实例
test_runner = TestRunner() 