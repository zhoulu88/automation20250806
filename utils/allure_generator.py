#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Allure结果文件生成器
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, List
from utils.logger import logger


class AllureGenerator:
    """Allure结果文件生成器"""
    
    def __init__(self, results_dir: str = "reports/allure-results"):
        self.results_dir = results_dir
        os.makedirs(results_dir, exist_ok=True)
    
    def generate_test_result(self, test_result: Dict[str, Any]) -> str:
        """生成单个测试用例的Allure结果文件"""
        try:
            # 生成唯一ID
            test_uuid = str(uuid.uuid4())
            
            # 创建测试结果数据
            allure_result = {
                "uuid": test_uuid,
                "name": f"{test_result.get('test_id', 'Unknown')} - {test_result.get('test_name', 'Unknown')}",
                "fullName": f"{test_result.get('test_id', 'Unknown')} - {test_result.get('test_name', 'Unknown')}",
                "status": "passed" if test_result.get('success') else "failed",
                "statusDetails": {
                    "message": test_result.get('error', '') if not test_result.get('success') else '',
                    "trace": ""
                },
                "stage": "finished",
                "description": f"接口测试: {test_result.get('interface_name', 'Unknown')}",
                "start": int(datetime.now().timestamp() * 1000),
                "stop": int(datetime.now().timestamp() * 1000),
                "labels": [
                    {"name": "suite", "value": "接口自动化测试"},
                    {"name": "testClass", "value": "APITest"},
                    {"name": "method", "value": test_result.get('method', 'GET')},
                    {"name": "severity", "value": "normal"}
                ],
                "links": [],
                "parameters": [
                    {"name": "URL", "value": test_result.get('url', 'N/A')},
                    {"name": "Method", "value": test_result.get('method', 'N/A')}
                ],
                "steps": self._generate_steps(test_result),
                "attachments": self._generate_attachments(test_result)
            }
            
            # 保存结果文件
            result_file = os.path.join(self.results_dir, f"{test_uuid}-result.json")
            with open(result_file, 'w', encoding='utf-8') as f:
                json.dump(allure_result, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Allure结果文件生成成功: {result_file}")
            return result_file
            
        except Exception as e:
            logger.error(f"生成Allure结果文件失败: {e}")
            return None
    
    def _generate_steps(self, test_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成测试步骤"""
        steps = []
        
        # 请求步骤
        steps.append({
            "name": "发送请求",
            "status": "passed",
            "start": int(datetime.now().timestamp() * 1000),
            "stop": int(datetime.now().timestamp() * 1000),
            "attachments": []
        })
        
        # 验证步骤
        validation_result = test_result.get('validation_result', {})
        if validation_result.get('success'):
            steps.append({
                "name": "响应验证",
                "status": "passed",
                "start": int(datetime.now().timestamp() * 1000),
                "stop": int(datetime.now().timestamp() * 1000),
                "attachments": []
            })
        else:
            steps.append({
                "name": "响应验证",
                "status": "failed",
                "start": int(datetime.now().timestamp() * 1000),
                "stop": int(datetime.now().timestamp() * 1000),
                "attachments": []
            })
        
        return steps
    
    def _generate_attachments(self, test_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """生成附件"""
        attachments = []
        
        # 请求信息附件
        request_info = f"""URL: {test_result.get('url', 'N/A')}
Method: {test_result.get('method', 'N/A')}
Params: {json.dumps(test_result.get('params', {}), ensure_ascii=False, indent=2)}"""
        
        request_file = os.path.join(self.results_dir, f"request-{uuid.uuid4()}.txt")
        with open(request_file, 'w', encoding='utf-8') as f:
            f.write(request_info)
        
        attachments.append({
            "name": "请求信息",
            "type": "text/plain",
            "source": os.path.basename(request_file)
        })
        
        # 响应信息附件
        if test_result.get('response_data'):
            response_file = os.path.join(self.results_dir, f"response-{uuid.uuid4()}.json")
            with open(response_file, 'w', encoding='utf-8') as f:
                json.dump(test_result.get('response_data'), f, ensure_ascii=False, indent=2)
            
            attachments.append({
                "name": "响应数据",
                "type": "application/json",
                "source": os.path.basename(response_file)
            })
        
        return attachments
    
    def generate_summary(self, test_results: List[Dict[str, Any]]) -> str:
        """生成测试总结文件"""
        try:
            total_count = len(test_results)
            passed_count = sum(1 for result in test_results if result.get('success'))
            failed_count = total_count - passed_count
            
            summary = {
                "total": total_count,
                "passed": passed_count,
                "failed": failed_count,
                "broken": 0,
                "skipped": 0,
                "unknown": 0
            }
            
            summary_file = os.path.join(self.results_dir, "summary.json")
            with open(summary_file, 'w', encoding='utf-8') as f:
                json.dump(summary, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Allure总结文件生成成功: {summary_file}")
            return summary_file
            
        except Exception as e:
            logger.error(f"生成Allure总结文件失败: {e}")
            return None


# 全局Allure生成器实例
allure_generator = AllureGenerator() 