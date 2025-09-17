# Edge One 部署指南

## 项目概述
心理健康问答系统 - 基于Flask的Web应用，集成腾讯智能体API和向量数据库功能。

## 部署前准备

### 1. 环境变量配置
确保以下环境变量已正确配置：

```bash
# Supabase 配置
SUPABASE_URL=your_supabase_project_url
SUPABASE_KEY=your_supabase_anon_key

# 腾讯智能体配置
TENCENT_AI_QUERY_AGENT_ID=your_query_agent_id
TENCENT_AI_ANALYSIS_AGENT_ID=your_analysis_agent_id
TENCENT_AI_QUERY_URL=your_query_agent_url
TENCENT_AI_ANALYSIS_URL=your_analysis_agent_url

# Flask 配置
FLASK_ENV=production
FLASK_DEBUG=False
SECRET_KEY=your_secret_key

# 向量数据库配置
OPENAI_API_KEY=your_openai_api_key
EMBEDDING_MODEL=text-embedding-ada-002
```

### 2. 数据库初始化
在Supabase控制台中执行以下SQL文件：
- `database_schema.sql` - 基础表结构
- `database_vector_schema.sql` - 向量数据库表结构

### 3. 依赖安装
```bash
pip install -r requirements.txt
```

## Edge One 部署步骤

### 1. 创建Edge One应用
1. 登录腾讯云Edge One控制台
2. 创建新的应用实例
3. 选择Python运行时环境

### 2. 上传代码
将以下文件上传到Edge One：
```
├── app.py                    # 主应用文件
├── run.py                   # 启动脚本
├── requirements.txt         # 依赖列表
├── tencent_ai_client.py    # 腾讯智能体客户端
├── vector_db_client.py     # 向量数据库客户端
├── templates/
│   └── index.html          # 前端模板
└── static/                 # 静态资源（如需要）
```

### 3. 配置启动命令
在Edge One控制台中设置启动命令：
```bash
python run.py
```

### 4. 环境变量设置
在Edge One控制台的环境变量配置中添加所有必要的环境变量。

### 5. 端口配置
确保应用监听正确的端口（默认5000）。

## 生产环境优化

### 1. 使用Gunicorn
修改启动命令为：
```bash
gunicorn --bind 0.0.0.0:5000 --workers 4 app:app
```

### 2. 日志配置
在生产环境中启用适当的日志级别：
```python
import logging
logging.basicConfig(level=logging.INFO)
```

### 3. 错误处理
确保所有API端点都有适当的错误处理和响应。

## 监控和维护

### 1. 健康检查
应用提供健康检查端点：
```
GET /health
```

### 2. 日志监控
监控应用日志以发现潜在问题：
- 数据库连接错误
- API调用失败
- 向量数据库操作异常

### 3. 性能监控
关注以下指标：
- 响应时间
- 错误率
- 资源使用情况

## 故障排除

### 常见问题
1. **数据库连接失败**
   - 检查Supabase URL和密钥
   - 确认网络连接

2. **腾讯智能体API调用失败**
   - 验证智能体ID和URL
   - 检查API密钥权限

3. **向量数据库操作失败**
   - 确认OpenAI API密钥有效
   - 检查向量扩展是否启用

### 调试模式
在开发环境中启用调试模式：
```bash
export FLASK_DEBUG=True
python run.py
```

## 安全注意事项

1. **环境变量安全**
   - 不要在代码中硬编码敏感信息
   - 使用安全的密钥管理服务

2. **API安全**
   - 实施适当的身份验证
   - 添加请求频率限制

3. **数据安全**
   - 启用数据库行级安全
   - 定期备份重要数据

## 更新和维护

### 代码更新
1. 在本地测试新功能
2. 更新requirements.txt（如有新依赖）
3. 部署到Edge One
4. 验证功能正常

### 数据库迁移
如需更新数据库结构：
1. 创建迁移脚本
2. 在测试环境验证
3. 在生产环境执行迁移

---

**注意**: 部署前请确保所有配置正确，并在测试环境中验证所有功能。