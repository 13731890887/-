# 心理健康问答系统 🧠💚

一个专业的心理健康咨询平台，基于Python Flask后端和腾讯智能体工作流，为心理健康接线员提供智能化的患者服务支持。

## ✨ 功能特性

### 🔍 核心功能
- **患者信息管理**: 根据电话号码快速查询和管理患者基本信息
- **通话记录系统**: 完整记录和查看历史通话内容，包括症状描述和专业建议
- **智能体交互**: 集成腾讯智能体进行实时智能问答和对话分析
- **知识库管理**: 支持心理健康知识上传、分类和向量搜索（可选功能）

### 🎨 用户体验
- **简洁界面**: 响应式Web界面，专为心理健康接线员优化设计
- **实时交互**: 流畅的用户交互体验，支持实时对话
- **数据安全**: 严格的数据保护和隐私安全措施

## 🛠️ 技术栈

| 技术领域 | 使用技术 | 说明 |
|---------|---------|------|
| **后端框架** | Python Flask | 轻量级Web框架，快速开发 |
| **数据库** | Supabase (PostgreSQL) | 现代化数据库服务，支持向量扩展 |
| **AI服务** | 腾讯智能体工作流 | 专业的AI对话和分析能力 |
| **前端技术** | HTML5 + CSS3 + JavaScript | 响应式现代化界面 |
| **部署平台** | Edge One (腾讯云) | 高性能边缘计算部署 |

## 📁 项目结构

```
AA3/
├── 📄 app.py                      # Flask主应用程序
├── 🤖 tencent_ai_client.py        # 腾讯智能体API客户端
├── 🗄️ vector_db_client.py         # 向量数据库客户端
├── 📋 requirements.txt            # Python依赖包列表
├── ⚙️ .env.example               # 环境变量配置示例
├── 🗃️ database_schema.sql        # 主数据库表结构
├── 🔍 database_vector_schema.sql # 向量数据库表结构
├── 🧪 test_*.py                  # 各种测试脚本
├── 📁 templates/
│   └── 🌐 index.html            # 主界面模板
├── 📁 static/
│   ├── 🎨 css/style.css         # 样式文件
│   └── ⚡ js/main.js            # 前端交互脚本
└── 📖 README.md                 # 项目说明文档
```

## 🚀 快速开始

### 📋 环境要求
- Python 3.8+
- Git
- 现代浏览器 (Chrome, Firefox, Safari, Edge)

### 1️⃣ 项目克隆与依赖安装

```bash
# 克隆项目
git clone https://github.com/13731890887/-.git
cd AA3

# 创建虚拟环境 (推荐)
python -m venv venv
venv\Scripts\activate  # Windows
# 或 venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt
```

### 2️⃣ 环境配置

```bash
# 复制环境变量模板
cp .env.example .env

# 编辑 .env 文件，填入您的配置信息：
```

**`.env` 文件配置内容：**

```env
# 🗄️ Supabase数据库配置
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_anon_key
SUPABASE_DB_URL=postgresql://user:password@host:port/database

# 🤖 腾讯智能体配置
TENCENT_AI_APP_ID=your_app_id
TENCENT_AI_TOKEN=your_token
TENCENT_AI_QUERY_URL=https://your-query-agent-url
TENCENT_AI_ANALYSIS_URL=https://your-analysis-agent-url

# ⚙️ Flask应用配置
FLASK_SECRET_KEY=your_secret_key_here
FLASK_ENV=development
FLASK_HOST=0.0.0.0
FLASK_PORT=5000

# 🧠 向量数据库配置 (可选)
OPENAI_API_KEY=your_openai_api_key
EMBEDDING_MODEL=text-embedding-ada-002
```

### 3️⃣ 数据库初始化

在Supabase控制台中依次执行：

1. **启用向量扩展**：
```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

2. **创建主要数据表**：
```bash
# 执行数据库初始化脚本
psql -f database_schema.sql
psql -f database_vector_schema.sql
```

### 4️⃣ 启动应用

```bash
# 启动开发服务器
python app.py

# 或使用run.py启动
python run.py
```

访问 http://localhost:5000 开始使用！

## 🗄️ 数据库架构

### 核心数据表

| 表名 | 功能 | 主要字段 |
|------|------|----------|
| `callers` | 来电者/患者信息 | `id`, `phone_number`, `name`, `created_at` |
| `call_records` | 通话记录 | `id`, `caller_id`, `symptoms_summary`, `advice_summary` |
| `knowledge_base` | 知识库 (可选) | `id`, `title`, `content`, `category`, `embedding` |

### 详细表结构

```sql
-- 来电者信息表
CREATE TABLE callers (
    id SERIAL PRIMARY KEY,
    phone_number VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 通话记录表
CREATE TABLE call_records (
    id SERIAL PRIMARY KEY,
    caller_id INTEGER REFERENCES callers(id),
    symptoms_summary TEXT,
    advice_summary TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 知识库表 (向量搜索)
CREATE TABLE knowledge_base (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    category VARCHAR(50),
    embedding vector(1536),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## 📡 API接口文档

### 来电者管理

| 接口 | 方法 | 功能 | 参数 |
|------|------|------|------|
| `/api/caller/<phone>` | GET | 查询来电者信息 | `phone`: 电话号码 |
| `/api/caller` | POST | 创建来电者记录 | `phone`, `name` |

### 智能体服务

| 接口 | 方法 | 功能 | 参数 |
|------|------|------|------|
| `/api/ai/query` | POST | 智能问答 | `message`, `caller_id` |
| `/api/ai/analysis` | POST | 对话分析 | `conversation_data` |

### 知识库管理

| 接口 | 方法 | 功能 | 参数 |
|------|------|------|------|
| `/api/knowledge/search` | POST | 向量搜索 | `query`, `limit` |
| `/api/knowledge/add` | POST | 添加知识 | `title`, `content`, `category` |

### 系统监控

| 接口 | 方法 | 功能 | 说明 |
|------|------|------|------|
| `/api/health` | GET | 健康检查 | 返回系统状态 |
| `/api/stats` | GET | 统计信息 | 返回使用统计 |

## 📖 使用指南

### 1. 来电者信息查询
1. 在主界面输入来电者电话号码
2. 系统自动查询并显示历史记录
3. 支持语义搜索和智能推荐

### 2. 智能体咨询
1. 在对话框中输入问题或症状描述
2. 智能体提供专业的心理健康建议
3. 系统自动记录对话内容

### 3. 对话记录分析
1. 查看完整的历史对话记录
2. 智能分析患者情绪和症状变化
3. 生成专业的咨询报告

### 4. 知识库管理
1. 上传心理健康相关文档
2. 自动分类和向量化处理
3. 支持语义搜索和智能推荐

## 🚀 部署指南

### 🌐 Edge One部署

#### 1️⃣ 准备部署文件
```bash
# 确保以下文件已配置
├── requirements.txt    # Python依赖列表
├── .env               # 生产环境变量
├── app.py            # Flask主应用
└── run.py            # 启动脚本
```

#### 2️⃣ Edge One配置
1. 登录腾讯云Edge One控制台
2. 创建新的Web应用项目
3. 上传项目文件（排除.env文件）
4. 配置环境变量（从.env.example复制）
5. 设置启动命令：`python app.py`

#### 3️⃣ 域名和SSL配置
- 🌍 配置自定义域名
- 🔒 启用HTTPS证书
- ⚡ 设置CDN加速

### 🐳 Docker部署（可选）

```dockerfile
# Dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

```bash
# 构建和运行
docker build -t psychological-health-system .
docker run -p 5000:5000 --env-file .env psychological-health-system
```

## 🛠️ 开发指南

### 📝 添加新功能
1. **后端API**: 在 `app.py` 中添加新路由
2. **前端界面**: 更新 `templates/index.html` 和 `static/`
3. **数据库**: 更新相应的SQL文件
4. **测试**: 添加相应的测试脚本

### 🧪 测试流程
```bash
# 启动开发服务器
python app.py

# 运行测试脚本
python test_api.py
python test_ai_detailed.py

# 访问测试页面
curl http://localhost:5000/api/health
```

### 📊 监控和日志
- **应用日志**: 输出到控制台和文件
- **健康检查**: `GET /api/health`
- **性能监控**: 集成APM工具（可选）

## ⚠️ 重要注意事项

### 🔐 安全最佳实践
- ✅ 生产环境使用强密码和随机密钥
- ✅ 定期更新Python依赖包版本
- ✅ 启用Supabase行级安全策略(RLS)
- ✅ 使用HTTPS和安全头部
- ❌ 不要在代码中硬编码敏感信息

### ⚡ 性能优化建议
- 🔍 为向量搜索配置适当的索引
- 📄 大数据量时实现分页查询
- 🌐 使用CDN加速静态资源
- 💾 实现Redis缓存（可选）

### 💾 备份和恢复
- 📅 定期备份Supabase数据库
- 💿 保存重要配置文件副本
- 🧪 定期测试恢复流程

## 🔧 故障排除

### 常见问题解决

| 问题 | 可能原因 | 解决方案 |
|------|----------|----------|
| 🔴 数据库连接失败 | URL/密钥错误 | 检查`.env`中的Supabase配置 |
| 🔴 AI API调用失败 | 腾讯智能体配置错误 | 验证APP_ID和TOKEN |
| 🔴 向量功能不可用 | 扩展未启用 | 在Supabase中启用vector扩展 |
| 🔴 端口占用 | 5000端口被占用 | 修改FLASK_PORT或停止占用进程 |

### 🆘 获取帮助
- 📧 技术支持：[创建Issue](https://github.com/13731890887/-/issues)
- 📖 文档：查看项目Wiki
- 💬 社区：加入讨论群组

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 🤝 贡献指南

欢迎贡献代码！请遵循以下步骤：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📊 项目统计

![GitHub stars](https://img.shields.io/github/stars/13731890887/-.svg?style=social)
![GitHub forks](https://img.shields.io/github/forks/13731890887/-.svg?style=social)
![GitHub issues](https://img.shields.io/github/issues/13731890887/-.svg)
![GitHub license](https://img.shields.io/github/license/13731890887/-.svg)

---

<div align="center">
  <strong>💚 用心理健康技术，温暖每一个心灵 💚</strong>
</div>