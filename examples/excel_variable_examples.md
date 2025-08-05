# Excel 变量值格式示例

## 问题说明
错误 "Extra data: line 1 column 7 (char 6)" 表示 JSON 解析失败，通常是因为 Excel 中的变量值格式不正确。

## 正确的变量值格式

### 1. 请求参数 (params) 列

#### JSON 格式 (推荐)
```
{"name": "张三", "age": 25, "email": "zhangsan@example.com"}
```

#### 表单格式
```
name=张三&age=25&email=zhangsan@example.com
```

#### 空值
```
(留空)
```

### 2. 期望结果 (expected_result) 列

#### JSON 格式
```
{"code": 200, "message": "success", "data": {"id": 1, "name": "张三"}}
```

#### 部分验证 (只验证关键字段)
```
{"code": 200, "message": "success"}
```

#### 空值 (不验证响应)
```
(留空)
```

### 3. 变量提取 (extract_vars) 列

#### JSONPath 格式
```
{"user_id": "$.data.id", "user_name": "$.data.name"}
```

#### 正则表达式格式
```
{"token": "regex:token\":\"([^\"]+)\""}
```

#### 简单路径格式
```
{"id": "data.id", "name": "data.name"}
```

#### 空值
```
(留空)
```

### 4. 数据库验证 (db_validation) 列

#### SQL 查询格式
```
{"sql": "SELECT * FROM users WHERE id = 1", "expected": [{"id": 1, "name": "张三"}]}
```

#### 简单查询
```
{"sql": "SELECT COUNT(*) FROM users", "expected": 10}
```

#### 空值
```
(留空)
```

## 常见错误示例

### ❌ 错误的 JSON 格式

1. **缺少引号**
   ```
   {name: 张三, age: 25}
   ```

2. **中文引号**
   ```
   {"name": "张三"，"age": 25}
   ```

3. **多余的逗号**
   ```
   {"name": "张三", "age": 25,}
   ```

4. **换行符**
   ```
   {"name": "张三",
    "age": 25}
   ```

5. **特殊字符未转义**
   ```
   {"message": "Hello "World""}
   ```

### ✅ 正确的 JSON 格式

1. **基本对象**
   ```
   {"name": "张三", "age": 25}
   ```

2. **嵌套对象**
   ```
   {"data": {"user": {"id": 1, "name": "张三"}}}
   ```

3. **数组**
   ```
   {"items": [{"id": 1}, {"id": 2}]}
   ```

4. **字符串转义**
   ```
   {"message": "Hello \"World\""}
   ```

5. **空值**
   ```
   {"data": null}
   ```

## Excel 模板示例

| 测试ID | 接口名称 | 请求方法 | 接口地址 | 请求参数 | 期望结果 | 变量提取 | 数据库验证 |
|--------|----------|----------|----------|----------|----------|----------|------------|
| TC001 | 创建用户 | POST | /api/users | {"name": "张三", "age": 25} | {"code": 200, "message": "success"} | {"user_id": "$.data.id"} | |
| TC002 | 获取用户 | GET | /api/users/1 | | {"code": 200, "data": {"id": 1}} | {"user_name": "$.data.name"} | {"sql": "SELECT * FROM users WHERE id = 1"} |
| TC003 | 更新用户 | PUT | /api/users/1 | {"name": "李四"} | {"code": 200} | | |

## 使用建议

1. **使用在线 JSON 验证工具** 验证格式是否正确
2. **避免在 Excel 中直接编辑复杂 JSON**，可以先在文本编辑器中编辑，然后复制到 Excel
3. **使用单引号包围 JSON 字符串**，避免 Excel 自动格式化
4. **测试前验证 JSON 格式**，确保没有语法错误

## 调试技巧

如果遇到解析错误，可以：

1. 将变量值复制到在线 JSON 验证工具中检查
2. 使用简单的测试用例验证格式
3. 逐步添加复杂字段，找出问题所在
4. 检查是否有隐藏字符或格式问题 