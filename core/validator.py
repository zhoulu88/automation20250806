import json
import re
from typing import Dict, Any, List, Optional
from deepdiff import DeepDiff
from utils.logger import logger
from utils.database import db_manager


class ResponseValidator:
    """响应验证器"""
    
    def __init__(self):
        self.extracted_vars = {}
    
    def validate_response(self, response_data: Any, expected_data: Any) -> Dict[str, Any]:
        """验证响应数据"""
        try:
            # 添加调试日志
            logger.info(f"开始验证响应数据...")
            logger.info(f"响应数据类型: {type(response_data)}")
            logger.info(f"期望数据类型: {type(expected_data)}")
            
            # 如果期望数据是字典，只验证期望数据中指定的字段
            if isinstance(expected_data, dict) and isinstance(response_data, dict):
                # 只验证期望数据中存在的字段
                filtered_response = {}
                for key in expected_data.keys():
                    if key in response_data:
                        filtered_response[key] = response_data[key]
                
                # 使用DeepDiff进行部分字段校验
                diff = DeepDiff(filtered_response, expected_data, ignore_order=True)
            else:
                # 使用DeepDiff进行全字段校验
                diff = DeepDiff(response_data, expected_data, ignore_order=True)
            
            if not diff:
                logger.info("响应数据验证通过")
                return {"success": True, "message": "验证通过"}
            else:
                logger.error(f"响应数据验证失败: {diff}")
                logger.error(f"详细差异信息: {diff.to_dict()}")
                return {"success": False, "message": str(diff), "diff": diff}
        except Exception as e:
            logger.error(f"响应验证异常: {e}")
            return {"success": False, "message": f"验证异常: {e}"}
    
    def validate_status_code(self, status_code: int, expected_status: int) -> bool:
        """验证状态码"""
        result = status_code == expected_status
        if result:
            logger.info(f"状态码验证通过: {status_code}")
        else:
            logger.error(f"状态码验证失败: 期望{expected_status}, 实际{status_code}")
        return result
    
    def validate_response_time(self, response_time: float, max_time: float) -> bool:
        """验证响应时间"""
        result = response_time <= max_time
        if result:
            logger.info(f"响应时间验证通过: {response_time:.2f}秒")
        else:
            logger.error(f"响应时间验证失败: 期望≤{max_time}秒, 实际{response_time:.2f}秒")
        return result
    
    def extract_variable(self, response_data: Any, extract_rule: str) -> Optional[str]:
        """提取变量"""
        try:
            if not extract_rule:
                return None
            
            # 支持JSONPath语法
            if extract_rule.startswith("$."):
                return self._extract_by_jsonpath(response_data, extract_rule)
            
            # 支持正则表达式
            if extract_rule.startswith("regex:"):
                pattern = extract_rule[6:]
                return self._extract_by_regex(response_data, pattern)
            
            # 支持简单路径
            return self._extract_by_path(response_data, extract_rule)
            
        except Exception as e:
            logger.error(f"变量提取失败: {e}")
            return None
    
    def _extract_by_jsonpath(self, data: Any, jsonpath: str) -> Optional[str]:
        """使用JSONPath提取"""
        try:
            # 简化版JSONPath实现
            path = jsonpath[2:]  # 去掉 "$."
            
            # 处理数组索引，如 data[0].id
            parts = []
            current_part = ""
            in_bracket = False
            
            for char in path:
                if char == '[':
                    if current_part:
                        parts.append(current_part)
                        current_part = ""
                    in_bracket = True
                elif char == ']':
                    if current_part:
                        parts.append(f"[{current_part}]")
                        current_part = ""
                    in_bracket = False
                elif char == '.' and not in_bracket:
                    if current_part:
                        parts.append(current_part)
                        current_part = ""
                else:
                    current_part += char
            
            if current_part:
                parts.append(current_part)
            
            current = data
            for part in parts:
                if isinstance(current, dict):
                    current = current.get(part)
                elif isinstance(current, list):
                    try:
                        if part.startswith("[") and part.endswith("]"):
                            index_str = part[1:-1]
                            if index_str.isdigit():
                                current = current[int(index_str)]
                            else:
                                return None
                        else:
                            current = current[int(part)]
                    except (ValueError, IndexError):
                        return None
                else:
                    return None
            
            return str(current) if current is not None else None
        except Exception as e:
            logger.error(f"JSONPath提取失败: {e}")
            return None
    
    def _extract_by_regex(self, data: Any, pattern: str) -> Optional[str]:
        """使用正则表达式提取"""
        try:
            text = json.dumps(data) if not isinstance(data, str) else data
            match = re.search(pattern, text)
            return match.group(1) if match else None
        except Exception as e:
            logger.error(f"正则提取失败: {e}")
            return None
    
    def _extract_by_path(self, data: Any, path: str) -> Optional[str]:
        """使用简单路径提取"""
        try:
            keys = path.split(".")
            current = data
            
            for key in keys:
                if isinstance(current, dict):
                    current = current.get(key)
                else:
                    return None
            
            return str(current) if current is not None else None
        except Exception as e:
            logger.error(f"路径提取失败: {e}")
            return None
    
    def validate_database(self, sql: str, expected_result: Any) -> Dict[str, Any]:
        """验证数据库"""
        try:
            if not sql:
                return {"success": True, "message": "无需数据库验证"}
            
            # 执行SQL查询
            result = db_manager.mysql_query(sql)
            
            if expected_result:
                # 验证查询结果
                validation_result = self.validate_response(result, expected_result)
                return validation_result
            else:
                # 只检查是否有数据
                has_data = len(result) > 0
                if has_data:
                    logger.info("数据库验证通过: 查询到数据")
                    return {"success": True, "message": "数据库验证通过"}
                else:
                    logger.error("数据库验证失败: 未查询到数据")
                    return {"success": False, "message": "数据库验证失败: 未查询到数据"}
                    
        except Exception as e:
            logger.error(f"数据库验证异常: {e}")
            return {"success": False, "message": f"数据库验证异常: {e}"}
    
    def set_extracted_var(self, key: str, value: str):
        """设置提取的变量"""
        self.extracted_vars[key] = value
        logger.info(f"提取变量: {key} = {value}")
    
    def get_extracted_var(self, key: str) -> Optional[str]:
        """获取提取的变量"""
        return self.extracted_vars.get(key)
    
    def replace_variables(self, text: str) -> str:
        """替换变量"""
        if not text:
            return text
        
        # 尝试解析为JSON，如果是JSON格式则进行智能替换
        try:
            import json
            data = json.loads(text)
            self._replace_variables_in_json(data)
            return json.dumps(data, ensure_ascii=False)
        except (json.JSONDecodeError, TypeError):
            # 如果不是JSON格式，使用智能字符串替换
            return self._replace_variables_in_string(text)
    
    def _replace_variables_in_string(self, text: str) -> str:
        """在字符串中进行智能变量替换"""
        logger.info(f"开始字符串变量替换，原始文本: {text}")
        logger.info(f"当前提取的变量: {self.extracted_vars}")
        
        for key, value in self.extracted_vars.items():
            placeholder = f"${{{key}}}"
            if placeholder in text:
                logger.info(f"字符串中替换变量: ${key} -> {value}")
                # 判断变量值是否为数字
                try:
                    # 尝试转换为数字
                    num_value = float(value)
                    # 如果是整数，直接替换
                    if num_value.is_integer():
                        text = text.replace(placeholder, str(int(num_value)))
                        logger.info(f"替换为数字: {int(num_value)}")
                    else:
                        text = text.replace(placeholder, str(num_value))
                        logger.info(f"替换为浮点数: {num_value}")
                except (ValueError, TypeError):
                    # 如果不是数字，需要加引号
                    # 查找变量在JSON中的位置，确保正确添加引号
                    import re
                    # 使用正则表达式查找变量位置，确保在JSON值位置添加引号
                    pattern = rf'([":,]\s*){re.escape(placeholder)}(\s*[,}}])'
                    replacement = r'\1"' + value + r'"\2'
                    text = re.sub(pattern, replacement, text)
                    logger.info(f"替换为字符串: \"{value}\"")
                    logger.info(f"替换后的文本: {text}")
            else:
                logger.info(f"变量 ${key} 不在文本中")
        
        logger.info(f"字符串变量替换完成，最终文本: {text}")
        return text
    
    def _replace_variables_in_json(self, data: Any):
        """递归替换JSON中的变量"""
        if isinstance(data, dict):
            for key, value in data.items():
                if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
                    var_name = value[2:-1]  # 去掉 ${ 和 }
                    if var_name in self.extracted_vars:
                        # 获取变量值
                        var_value = self.extracted_vars[var_name]
                        logger.info(f"替换变量: {key} = ${var_name} -> {var_value}")
                        # 判断变量值是否为数字
                        try:
                            # 尝试转换为数字
                            num_value = float(var_value)
                            # 如果是整数，保持为整数
                            if num_value.is_integer():
                                data[key] = int(num_value)
                                logger.info(f"设置为数字: {key} = {int(num_value)}")
                            else:
                                data[key] = num_value
                                logger.info(f"设置为浮点数: {key} = {num_value}")
                        except (ValueError, TypeError):
                            # 如果不是数字，保持为字符串（JSON会自动加引号）
                            data[key] = var_value
                            logger.info(f"设置为字符串: {key} = {var_value}")
                elif isinstance(value, (dict, list)):
                    self._replace_variables_in_json(value)
        elif isinstance(data, list):
            for item in data:
                if isinstance(item, (dict, list)):
                    self._replace_variables_in_json(item)


# 全局验证器实例
validator = ResponseValidator() 