# 实际接口变量提取示例

## 根据您提供的接口数据，以下是正确的变量提取格式

### 1. 新增接口返回数据
```json
{
    "message": "操作成功",
    "code": "0",
    "data": 248,
    "success": true
}
```

#### ✅ 正确的变量提取格式
```json
{"record_id": "$.data", "response_code": "$.code", "success_flag": "$.success"}
```

### 2. 修改接口返回数据
```json
{
    "message": "操作成功",
    "code": "0",
    "data": {
        "id": 248,
        "creator": 10804248,
        "creatorName": "zl管理员",
        "projectName": "蠡湖未来城规划展示馆",
        "segmentName": "蠡湖工程监管标段2",
        "operatorName": "接口",
        "operationTypeName": "建筑电工",
        "qualificationNumber": "1212"
    },
    "success": true
}
```

#### ✅ 正确的变量提取格式
```json
{"record_id": "$.data.id", "creator_id": "$.data.creator", "creator_name": "$.data.creatorName", "project_name": "$.data.projectName", "segment_name": "$.data.segmentName", "operator_name": "$.data.operatorName", "operation_type": "$.data.operationTypeName", "qualification_number": "$.data.qualificationNumber"}
```

### 3. 查询接口返回数据
```json
{
    "message": "操作成功",
    "code": "0",
    "data": {
        "total": 3,
        "pageNo": 1,
        "pageSize": 10,
        "totalPage": 3,
        "data": [
            {
                "id": 248,
                "creator": 10804248,
                "creatorName": "zl管理员",
                "projectName": "蠡湖未来城规划展示馆",
                "segmentName": "蠡湖工程监管标段2",
                "operatorName": "接口",
                "operationTypeName": "建筑电工",
                "qualificationNumber": "12121"
            }
        ]
    },
    "success": true
}
```

#### ✅ 正确的变量提取格式
```json
{"total_count": "$.data.total", "page_no": "$.data.pageNo", "page_size": "$.data.pageSize", "total_page": "$.data.totalPage", "first_record_id": "$.data.data[0].id", "first_creator_name": "$.data.data[0].creatorName", "first_project_name": "$.data.data[0].projectName"}
```

## Excel 测试用例示例

| 测试ID | 接口名称 | 请求方法 | 接口地址 | 请求参数 | 期望结果 | 变量提取 | 数据库验证 |
|--------|----------|----------|----------|----------|----------|----------|------------|
| TC001 | 新增记录 | POST | /api/records | {"operatorName": "接口", "operationType": "A"} | {"code": "0", "success": true} | {"record_id": "$.data", "response_code": "$.code"} | |
| TC002 | 修改记录 | PUT | /api/records/248 | {"operatorName": "接口更新"} | {"code": "0", "success": true} | {"record_id": "$.data.id", "creator_name": "$.data.creatorName"} | |
| TC003 | 查询记录 | GET | /api/records | | {"code": "0", "success": true} | {"total_count": "$.data.total", "first_record_id": "$.data.data[0].id"} | {"sql": "SELECT COUNT(*) FROM records", "expected": 3} |

## 常见错误示例

### ❌ 错误的格式
```json
{"record_id": "$.data.id", "creator_name": "$.data.creatorName",}  // 多余逗号
{"record_id": "$.data.id"，"creator_name": "$.data.creatorName"}  // 中文引号
{"record_id": $.data.id, "creator_name": $.data.creatorName}      // 缺少引号
```

### ✅ 正确的格式
```json
{"record_id": "$.data.id", "creator_name": "$.data.creatorName"}
```

## 变量提取规则说明

### JSONPath 语法
- `$.data` - 提取 data 字段的值
- `$.data.id` - 提取 data.id 字段的值
- `$.data.data[0].id` - 提取数组中第一个元素的 id 字段
- `$.code` - 提取 code 字段的值

### 简单路径语法
- `data.id` - 提取 data.id 字段的值
- `data.creatorName` - 提取 data.creatorName 字段的值
- `data.data[0].id` - 提取数组中第一个元素的 id 字段

## 使用建议

1. **使用 JSONPath 语法** (`$.field.path`) 更准确
2. **避免在 Excel 中直接编辑**，先在文本编辑器中编辑
3. **使用在线 JSON 验证工具** 检查格式
4. **测试前验证** 变量提取规则是否正确

## 调试技巧

如果遇到 "Extra data" 错误：
1. 将变量提取规则复制到在线 JSON 验证工具中检查
2. 确保没有多余逗号、中文引号等格式问题
3. 逐步添加变量，找出问题所在
4. 检查是否有隐藏字符 