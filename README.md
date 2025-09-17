# 心理健康问答系统

基于Python Flask后端和腾讯智能体工作流的心理健康问答系统，面向接线员使用。

## 功能特性

- **患者信息管理**: 根据电话号码查询和管理患者基本信息
- **通话记录系统**: 记录和查看历史通话内容，包括症状和建议
- **智能体交互**: 集成腾讯智能体进行智能问答和对话分析
- **知识库管理**: 支持知识上传、分类和向量搜索（可选功能）
- **简洁界面**: 响应式Web界面，专为心理健康接线员设计

## 技术栈

- **后端**: Python Flask
- **数据库**: Supabase (PostgreSQL + 向量扩展)
- **AI服务**: 腾讯智能体工作流
- **前端**: HTML + CSS + JavaScript
- **部署**: Edge One (腾讯云)

## 项目结构

```
AA3/
├── app.py                      # Flask主应用
├── tencent_ai_client.py        # 腾讯智能体API客户端
├── vector_db_client.py         # 向量数据库客户端
├── requirements.txt            # Python依赖
├── .env.example               # 环境变量示例
├── database_schema.sql        # 主数据库表结构
├── database_vector_schema.sql # 向量数据库表结构
├── templates/
│   └── index.html            # 前端界面
└── README.md                 # 项目说明
```

## 安装和配置

### 1. 环境准备

```bash
# 克隆项目到本地
cd c:\Users\Administrator\Desktop\AA3

# 安装Python依赖
pip install -r requirements.txt
```

### 2. 环境变量配置

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# Supabase配置
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key

# 腾讯智能体配置
TENCENT_AI_APP_ID=your_app_id
TENCENT_AI_TOKEN=your_token
TENCENT_AI_QUERY_URL=https://your-query-agent-url
TENCENT_AI_ANALYSIS_URL=https://your-analysis-agent-url

# Flask配置
FLASK_SECRET_KEY=your_secret_key
FLASK_ENV=development

# 向量数据库配置 (可选，用于embedding)
OPENAI_API_KEY=your_openai_api_key
EMBEDDING_MODEL=text-embedding-ada-002
```

### 3. 数据库设置

在Supabase控制台中执行以下SQL文件：

1. 执行 `database_schema.sql` 创建主要数据表
2. 执行 `database_vector_schema.sql` 创建向量数据库表

**注意**: 向量功能需要在Supabase中启用 `vector` 扩展。

## 数据库结构

系统使用两个核心数据表：

### 1. 患者/来电者信息表 (callers)
- `id`: UUID主键
- `phone_number`: 电话号码（唯一）
- `name`: 姓名或昵称
- `created_at`: 创建时间
- `updated_at`: 更新时间

### 2. 通话记录表 (call_records)
- `id`: UUID主键
- `caller_id`: 关联患者ID
- `call_date`: 通话日期
- `symptoms_summary`: 症状摘要
- `advice_summary`: 建议摘要
- `full_record_text`: 完整对话记录
- `created_at`: 创建时间

### 4. 启动应用

```bash
python app.py
```

应用将在 `http://localhost:5000` 启动。

## API接口

### 来电者管理
- `GET /api/caller/<phone_number>` - 获取来电者信息
- `POST /api/caller` - 创建或更新来电者信息

### 智能体服务
- `POST /api/query-ai` - 查询智能体建议
- `POST /api/analyze-conversation` - 分析对话内容

### 知识库管理
- `POST /api/upload-knowledge` - 上传知识到向量库
- `POST /api/search-knowledge` - 搜索知识库

### 系统监控
- `GET /api/health` - 健康检查

## 使用说明

### 1. 来电者信息查询
- 输入手机号码查询来电者历史信息
- 系统自动显示通话记录和基本信息

### 2. 智能体咨询
- 输入问题获取AI智能体的专业建议
- 支持心理健康相关的各类咨询

### 3. 对话记录分析
- 上传对话内容进行AI分析
- 自动提取关键信息和建议

### 4. 知识库管理
- 上传专业知识文档
- 支持分类和标签管理
- 自动向量化存储便于检索

## 部署到Edge One

### 1. 准备部署文件

确保以下文件已配置：
- `requirements.txt` - 依赖列表
- `.env` - 生产环境变量
- `app.py` - 主应用文件

### 2. Edge One配置

1. 在腾讯云Edge One控制台创建新应用
2. 上传项目文件
3. 配置环境变量
4. 设置启动命令：`python app.py`

### 3. 域名和SSL

- 配置自定义域名
- 启用HTTPS证书
- 设置CDN加速

## 开发说明

### 添加新功能

1. 在 `app.py` 中添加新的路由
2. 更新前端 `templates/index.html`
3. 如需数据库更改，更新相应的SQL文件

### 测试

```bash
# 启动开发服务器
python app.py

# 访问测试页面
http://localhost:5000
```

### 日志和监控

- 应用日志输出到控制台
- 健康检查接口：`/api/health`
- 错误信息包含详细的调试信息

## 注意事项

1. **安全性**
   - 生产环境请使用强密码和密钥
   - 定期更新依赖包版本
   - 启用Supabase的行级安全策略

2. **性能优化**
   - 向量搜索需要适当的索引配置
   - 大量数据时考虑分页查询
   - 使用CDN加速静态资源

3. **备份和恢复**
   - 定期备份Supabase数据
   - 保存重要的配置文件
   - 测试恢复流程

## 故障排除

### 常见问题

1. **数据库连接失败**
   - 检查Supabase URL和密钥
   - 确认网络连接正常

2. **智能体API调用失败**
   - 验证腾讯智能体配置
   - 检查API密钥和URL

3. **向量功能不可用**
   - 确认Supabase已启用vector扩展
   - 检查OpenAI API配置

### 联系支持

如遇到问题，请检查：
1. 环境变量配置
2. 依赖包版本
3. 数据库表结构
4. API接口响应

## 更新日志

- v1.0.0 - 初始版本，包含基础功能
- 支持来电者管理、智能体咨询、对话分析、知识库上传