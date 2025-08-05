import openpyxl
import json
from typing import Dict, Any, List, Optional
from utils.logger import logger


class ExcelManager:
    """Excel管理器"""
    
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.workbook = None
        self.worksheet = None
    
    def load_workbook(self) -> bool:
        """加载Excel工作簿"""
        try:
            self.workbook = openpyxl.load_workbook(self.file_path)
            logger.info(f"Excel文件加载成功: {self.file_path}")
            return True
        except Exception as e:
            logger.error(f"Excel文件加载失败: {e}")
            return False
    
    def get_worksheet(self, sheet_name: str = None) -> bool:
        """获取工作表"""
        try:
            if sheet_name:
                self.worksheet = self.workbook[sheet_name]
            else:
                self.worksheet = self.workbook.active
            
            logger.info(f"工作表获取成功: {self.worksheet.title}")
            return True
        except Exception as e:
            logger.error(f"工作表获取失败: {e}")
            return False
    
    def get_headers(self) -> List[str]:
        """获取表头"""
        headers = []
        for cell in self.worksheet[1]:
            headers.append(cell.value)
        return headers
    
    def read_test_cases(self) -> List[Dict[str, Any]]:
        """读取测试用例"""
        if not self.worksheet:
            logger.error("工作表未加载")
            return []
        
        headers = self.get_headers()
        test_cases = []
        
        for row in self.worksheet.iter_rows(min_row=2):
            case = {}
            for i, cell in enumerate(row):
                if i < len(headers):
                    case[headers[i]] = cell.value
            test_cases.append(case)
        
        logger.info(f"读取到 {len(test_cases)} 条测试用例")
        return test_cases
    
    def write_result(self, row_index: int, column_name: str, value: Any) -> bool:
        """写入测试结果"""
        try:
            headers = self.get_headers()
            if column_name in headers:
                col_index = headers.index(column_name) + 1
                self.worksheet.cell(row=row_index, column=col_index, value=value)
                return True
            else:
                logger.error(f"列名不存在: {column_name}")
                return False
        except Exception as e:
            logger.error(f"写入结果失败: {e}")
            return False
    
    def save_workbook(self) -> bool:
        """保存工作簿"""
        try:
            self.workbook.save(self.file_path)
            logger.info("Excel文件保存成功")
            return True
        except Exception as e:
            logger.error(f"Excel文件保存失败: {e}")
            return False
    
    def create_template(self, headers: List[str]) -> bool:
        """创建Excel模板"""
        try:
            self.workbook = openpyxl.Workbook()
            self.worksheet = self.workbook.active
            self.worksheet.title = "测试用例"
            
            # 写入表头
            for i, header in enumerate(headers, 1):
                self.worksheet.cell(row=1, column=i, value=header)
            
            # 保存文件
            self.save_workbook()
            logger.info("Excel模板创建成功")
            return True
        except Exception as e:
            logger.error(f"Excel模板创建失败: {e}")
            return False


def create_test_case_template(file_path: str = "test_cases.xlsx"):
    """创建测试用例模板"""
    headers = [
        "测试编号",
        "测试用例名称",
        "接口名称",
        "接口url",
        "请求方法",
        "请求数据类型",
        "请求参数",
        "数据库验证",
        "关联接口",
        "提取变量",
        "响应时间(ms)",
        "预期结果",
        "执行结果"
    ]
    
    excel_manager = ExcelManager(file_path)
    return excel_manager.create_template(headers) 