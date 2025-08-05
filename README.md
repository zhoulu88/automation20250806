# 接口自动化测试框架

基于Python语言+pytest框架+requests接口+excel管理用例+allure报告+DeepDiff全字段校验的完整接口自动化测试框架。

## 功能特性

### ✅ 核心功能
- **增删改查接口关联测试** - 支持接口间的数据关联和依赖
- **Mock服务** - 内置Mock服务器，支持动态配置响应
- **数据驱动** - 通过Excel文件管理测试用例
- **全字段校验** - 使用DeepDiff进行精确的响应数据验证
- **数据库验证** - 支持MySQL、MongoDB、Redis数据库验证
- **异步测试** - 支持pytest异步测试，提高执行效率

### ✅ 日志和监控
- **详细日志记录** - 控制台和文件双重日志
- **响应时间监控** - 记录并验证接口响应时间
- **重试机制** - 对不稳定接口自动重试
- **实时控制台输出** - 按需求格式打印测试结果

### ✅ 通知和报告
- **多平台通知** - 支持邮件、企业微信、钉钉通知
- **Allure报告** - 生成美观的HTML测试报告
- **Excel结果回写** - 测试结果自动回写到Excel文件

### ✅ 部署和集成
- **Jenkins集成** - 支持CI/CD流水线
- **多环境支持** - 支持web、app不同环境配置
- **Token认证** - 灵活的认证方式支持

## 项目结构

```
JKZDH/
├── config/                 # 配置文件
│   └── config.yaml        # 主配置文件
├── core/                  # 核心模块
│   ├── http_client.py     # HTTP客户端
│   ├── test_runner.py     # 测试运行器
│   └── validator.py       # 响应验证器
├── utils/                 # 工具模块
│   ├── config_manager.py  # 配置管理器
│   ├── database.py        # 数据库管理器
│   ├── excel_manager.py   # Excel管理器
│   ├── logger.py          # 日志管理器
│   └── notification.py    # 通知管理器
├── mock/                  # Mock服务
│   └── mock_server.py     # Mock服务器
├── examples/              # 示例测试
│   ├── user_management_test.py  # 用户管理接口测试
│   └── file_upload_test.py      # 文件上传接口测试
├── logs/                  # 日志文件
├── reports/               # 测试报告
├── requirements.txt        # 依赖包
├── run_tests.py           # 主运行脚本
├── pytest.ini            # pytest配置
├── Jenkinsfile           # Jenkins配置
└── README.md             # 使用文档
```

## 快速开始

### 1. 环境准备

```bash
# 安装Python 3.8+
python --version

# 安装依赖
pip install -r requirements.txt
```

### 2. 配置环境

编辑 `config/config.yaml` 文件，配置您的环境信息：

```yaml
# 数据库配置
database:
  mysql:
    host: "localhost"
    port: 3306
    user: "root"
    password: "123456"
    database: "test_db"

# 测试环境配置
environments:
  web:
    base_url: "https://api.example.com"
    headers:
      User-Agent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
      Content-Type: "application/json"
```

### 3. 创建测试用例模板

```bash
python run_tests.py --create-template
```

这将创建 `test_cases.xlsx` 文件，包含以下字段：

| 字段名 | 说明 | 示例 |
|--------|------|------|
| 测试编号 | 唯一标识 | TC001 |
| 测试用例名称 | 测试描述 | 获取用户列表 |
| 接口名称 | 接口功能 | 获取用户列表 |
| 接口url | 请求地址 | /api/users |
| 请求方法 | HTTP方法 | GET |
| 请求数据类型 | 数据格式 | json |
| 请求参数 | 请求参数 | {"page": 1, "size": 10} |
| 数据库验证 | SQL验证 | SELECT COUNT(*) FROM users |
| 关联接口 | 依赖接口 | TC001 |
| 提取变量 | 变量提取 | {"user_id": "$.data.id"} |
| 响应时间(ms) | 超时时间 | 3000 |
| 预期结果 | 期望响应 | {"code": 200, "message": "success"} |
| 执行结果 | 测试结果 | 通过/失败 |

### 4. 运行测试

```bash
# 从Excel文件运行测试
python run_tests.py --excel test_cases.xlsx

# 运行测试并生成报告
python run_tests.py --excel test_cases.xlsx --report

# 运行测试并发送通知
python run_tests.py --excel test_cases.xlsx --report --notify

# 运行pytest测试
pytest examples/ -v
```

## 接口关联示例

### 用户管理接口关联测试

```python
# 1. 创建用户
test_case = {
    "测试编号": "TC001",
    "测试用例名称": "创建用户",
    "接口名称": "创建用户",
    "接口url": "/api/users",
    "请求方法": "POST",
    "请求参数": '{"name": "张三", "email": "zhangsan@example.com"}',
    "提取变量": '{"user_id": "$.data.id"}',
    "预期结果": '{"code": 200, "message": "success"}'
}

# 2. 获取用户详情（使用上一步提取的user_id）
test_case = {
    "测试编号": "TC002",
    "测试用例名称": "获取用户详情",
    "接口名称": "获取用户详情",
    "接口url": "/api/users/${user_id}",  # 使用变量
    "请求方法": "GET",
    "关联接口": "TC001",  # 关联到TC001
    "预期结果": '{"code": 200, "data": {"name": "张三"}}'
}
```

## Mock服务使用

### 启动Mock服务器

```python
from mock.mock_server import mock_server

# 启动Mock服务器
mock_server.start()

# 添加Mock数据
mock_server.add_mock_data(
    "GET /api/users",
    {
        "code": 200,
        "message": "success",
        "data": {
            "users": [
                {"id": 1, "name": "张三"},
                {"id": 2, "name": "李四"}
            ]
        }
    }
)

# 停止Mock服务器
mock_server.stop()
```

### 动态配置Mock

```bash
# 通过API配置Mock
curl -X POST http://localhost:8080/mock/config \
  -H "Content-Type: application/json" \
  -d '{
    "endpoint": "GET /api/users",
    "response": {"code": 200, "data": []},
    "status_code": 200,
    "delay": 1000
  }'
```

## 数据库验证

### MySQL验证

```python
# 在测试用例中配置数据库验证
test_case = {
    "数据库验证": "SELECT COUNT(*) as count FROM users WHERE status = 'active'",
    # 或者验证具体数据
    "数据库验证": "SELECT * FROM users WHERE email = 'test@example.com'"
}
```

### MongoDB验证

```python
from utils.database import db_manager

# 查询MongoDB
result = db_manager.mongo_query("users", {"status": "active"})
print(f"查询到 {len(result)} 条记录")
```

## 变量提取和关联

### JSONPath提取

```python
# 提取用户ID
test_case = {
    "提取变量": '{"user_id": "$.data.id", "user_name": "$.data.name"}'
}

# 在后续测试中使用
test_case = {
    "接口url": "/api/users/${user_id}/profile",
    "请求参数": '{"name": "${user_name}"}'
}
```

### 正则表达式提取

```python
# 使用正则表达式提取
test_case = {
    "提取变量": '{"token": "regex:token=([a-zA-Z0-9]+)"}'
}
```

## 异步测试

### 编写异步测试

```python
import pytest

@pytest.mark.asyncio
async def test_async_operations():
    """异步测试示例"""
    test_cases = [
        {
            "测试编号": "TC001",
            "接口url": "/api/users",
            "请求方法": "GET"
        },
        {
            "测试编号": "TC002", 
            "接口url": "/api/products",
            "请求方法": "GET"
        }
    ]
    
    # 异步运行多个测试
    results = test_runner.run_async_tests(test_cases)
    
    for result in results:
        assert result["success"] == True
```

## 文件上传测试

### 单文件上传

```python
from core.http_client import http_client

# 上传文件
response = http_client.upload_file(
    "/api/upload",
    "test_files/document.pdf",
    "file"
)

assert response.status_code == 200
```

### 批量文件上传

```python
# 批量上传
files = [
    ("files", open("file1.txt", "rb")),
    ("files", open("file2.jpg", "rb"))
]

response = http_client.post("/api/upload/batch", files=files)
```

## 通知配置

### 邮件通知

```yaml
# config/config.yaml
email:
  smtp_server: "smtp.qq.com"
  smtp_port: 587
  sender_email: "your_email@qq.com"
  sender_password: "your_password"
  recipients: ["recipient@example.com"]
```

### 企业微信通知

```yaml
wechat:
  webhook_url: "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=YOUR_KEY"
```

### 钉钉通知

```yaml
dingtalk:
  webhook_url: "https://oapi.dingtalk.com/robot/send?access_token=YOUR_TOKEN"
```

## Jenkins集成

### 配置Jenkins Pipeline

1. 在Jenkins中创建新的Pipeline项目
2. 配置Git仓库地址
3. 使用项目中的 `Jenkinsfile`

### 定时运行

在Jenkins中配置定时构建：

```
# 每天凌晨2点运行
H 2 * * *
```

## 测试报告

### Allure报告

```bash
# 生成Allure报告
allure generate reports/allure-results --clean -o reports/allure-report

# 查看报告
allure open reports/allure-report
```

### HTML报告

```bash
# 运行测试生成HTML报告
pytest --html=reports/report.html --self-contained-html
```

## 常见问题

### Q: 如何处理不同环境的配置？

A: 在 `config/config.yaml` 中配置多个环境：

```yaml
environments:
  web:
    base_url: "https://api.example.com"
    headers: {...}
  app:
    base_url: "https://api.example.com"
    headers: {...}
```

使用时指定环境：

```python
http_client = HttpClient(env_type="app")
```

### Q: 如何处理认证token？

A: 支持多种认证方式：

```python
# 设置Bearer Token
http_client.set_token("your_token")

# 设置自定义请求头
http_client.set_headers({
    "Authorization": "Bearer your_token",
    "X-Custom-Header": "value"
})
```

### Q: 如何扩展Mock服务？

A: Mock服务器支持动态配置：

```python
# 添加延迟响应
mock_server.add_mock_data(
    "GET /api/slow",
    {"data": "slow response"},
    delay=2000  # 2秒延迟
)

# 添加错误响应
mock_server.add_mock_data(
    "GET /api/error",
    {"error": "server error"},
    status_code=500
)
```

## 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

## 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件
- 企业微信群

---

**注意**: 请根据您的实际环境修改配置文件中的数据库连接、邮件配置等信息。 