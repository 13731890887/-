# 向量库查询使用指南

## 概述

本项目集成了向量数据库功能，用于存储和检索医疗知识库内容。向量库支持语义搜索，能够根据问题的含义找到相关的医疗知识。

## 系统架构

### 核心组件

1. **VectorDBClient** (`vector_db_client.py`) - 向量数据库客户端
2. **Supabase** - 云端向量数据库服务
3. **Embedding服务** - 文本向量化（支持OpenAI API或本地模拟）

## 使用方法

### 1. 环境配置

在 `.env` 文件中配置以下参数：

```env
# Supabase配置
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key

# OpenAI Embedding配置（可选）
OPENAI_API_KEY=your_openai_api_key
EMBEDDING_MODEL=text-embedding-ada-002
```

### 2. 数据库初始化

执行 `database_vector_schema.sql` 创建向量数据库表：

```sql
-- 主要表结构
CREATE TABLE knowledge_base (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    embedding vector(1536), -- 向量存储
    metadata JSONB DEFAULT '{}',
    chunk_index INTEGER DEFAULT 0,
    total_chunks INTEGER DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 备用表（文本搜索）
CREATE TABLE knowledge_fallback (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    metadata TEXT DEFAULT '{}',
    chunk_index INTEGER DEFAULT 0,
    total_chunks INTEGER DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### 3. API接口使用

#### 3.1 上传知识到向量库

**接口**: `POST /api/upload-knowledge`

**请求参数**:
```json
{
    "title": "知识标题",
    "content": "知识内容",
    "category": "分类",
    "tags": ["标签1", "标签2"]
}
```

**响应示例**:
```json
{
    "success": true,
    "message": "成功上传 2 / 2 个文本块",
    "chunks_uploaded": 2,
    "total_chunks": 2
}
```

#### 3.2 搜索知识库

**接口**: `POST /api/search-knowledge`

**请求参数**:
```json
{
    "query": "搜索关键词或问题",
    "limit": 5
}
```

**响应示例**:
```json
{
    "success": true,
    "results": [
        {
            "id": "uuid",
            "title": "相关知识标题",
            "content": "相关知识内容",
            "metadata": {},
            "similarity": 0.85
        }
    ],
    "count": 1
}
```

### 4. 前端集成

#### 4.1 上传知识

```javascript
async function uploadKnowledge() {
    const title = document.getElementById('knowledgeTitle').value.trim();
    const content = document.getElementById('knowledgeContent').value.trim();
    const category = document.getElementById('knowledgeCategory').value;
    const tagsInput = document.getElementById('knowledgeTags').value.trim();
    
    const tags = tagsInput ? tagsInput.split(',').map(tag => tag.trim()) : [];
    
    const response = await fetch('/api/upload-knowledge', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            title: title,
            content: content,
            category: category,
            tags: tags
        })
    });
    
    const result = await response.json();
    if (result.success) {
        alert('知识上传成功！');
    } else {
        alert('上传失败：' + result.message);
    }
}
```

#### 4.2 搜索知识

```javascript
async function searchKnowledge(query) {
    const response = await fetch('/api/search-knowledge', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            query: query,
            limit: 5
        })
    });
    
    const result = await response.json();
    if (result.success) {
        return result.results;
    } else {
        console.error('搜索失败：', result.error);
        return [];
    }
}
```

### 5. 智能问答集成

系统会自动在智能问答中使用向量库：

```python
# 在 app.py 中的智能问答接口
@app.route('/api/ai-query', methods=['POST'])
def ai_query():
    question = data.get('question', '').strip()
    
    # 搜索相关知识
    knowledge_context = ""
    if vector_client:
        search_results = vector_client.search_knowledge(question, limit=3)
        knowledge_context = "\n".join([result.get('content', '') for result in search_results])
    
    # 构建查询内容
    query_content = f"用户问题: {question}\n\n相关知识库信息:\n{knowledge_context}" if knowledge_context else question
    
    # 调用AI服务
    response = ai_client.query_knowledge_base(query_content)
    return jsonify(response)
```

### 6. 核心功能说明

#### 6.1 文本分块 (Text Chunking)

长文本会自动分割成小块存储：

```python
def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
    """
    将长文本分割成小块
    - chunk_size: 每块大小（默认500字符）
    - overlap: 重叠字符数（默认50字符）
    """
```

#### 6.2 向量生成 (Embedding Generation)

支持两种向量生成方式：

1. **OpenAI API** (推荐)：使用 `text-embedding-ada-002` 模型
2. **本地模拟**：基于文本哈希的确定性向量（用于测试）

#### 6.3 相似度搜索

使用余弦相似度进行向量搜索：

```sql
-- Supabase向量搜索函数
CREATE OR REPLACE FUNCTION search_knowledge_by_embedding(
    query_embedding vector(1536),
    match_threshold float DEFAULT 0.7,
    match_count int DEFAULT 5
)
```

### 7. 故障排除

#### 7.1 常见问题

1. **向量扩展未启用**
   - 确保Supabase项目已启用 `vector` 扩展
   - 在SQL编辑器中执行：`CREATE EXTENSION IF NOT EXISTS vector;`

2. **Embedding API调用失败**
   - 检查 `OPENAI_API_KEY` 配置
   - 系统会自动降级到本地模拟向量

3. **搜索结果为空**
   - 检查知识库是否有数据
   - 尝试使用更通用的搜索词

#### 7.2 备用方案

如果向量搜索不可用，系统会自动使用文本搜索：

```python
# 备用文本搜索
result = self.supabase.table('knowledge_fallback').select('*').ilike('content', f'%{query}%').limit(limit).execute()
```

### 8. 性能优化建议

1. **索引优化**：确保向量字段有适当的索引
2. **分块策略**：根据内容类型调整分块大小
3. **缓存机制**：对频繁查询的结果进行缓存
4. **批量操作**：大量数据上传时使用批量接口

### 9. 安全考虑

1. **访问控制**：使用Supabase的RLS（行级安全）
2. **API密钥**：妥善保管OpenAI API密钥
3. **数据验证**：对上传内容进行适当验证

## 总结

向量库为医疗咨询系统提供了强大的知识检索能力，通过语义搜索可以更准确地找到相关医疗知识，提升AI问答的质量和准确性。