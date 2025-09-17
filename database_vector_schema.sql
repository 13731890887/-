-- 向量数据库表结构
-- 需要在Supabase中启用向量扩展

-- 启用向量扩展 (需要在Supabase控制台中执行)
-- CREATE EXTENSION IF NOT EXISTS vector;

-- 知识库向量表 (主表，需要向量扩展支持)
CREATE TABLE IF NOT EXISTS knowledge_base (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    embedding vector(1536), -- OpenAI embedding维度
    metadata JSONB DEFAULT '{}',
    chunk_index INTEGER DEFAULT 0,
    total_chunks INTEGER DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 知识库备用表 (不依赖向量扩展)
CREATE TABLE IF NOT EXISTS knowledge_fallback (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    metadata TEXT DEFAULT '{}', -- JSON字符串格式
    chunk_index INTEGER DEFAULT 0,
    total_chunks INTEGER DEFAULT 1,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- 为向量表创建索引 (如果向量扩展可用)
-- CREATE INDEX IF NOT EXISTS knowledge_base_embedding_idx ON knowledge_base 
-- USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- 为备用表创建全文搜索索引
CREATE INDEX IF NOT EXISTS knowledge_fallback_content_idx ON knowledge_fallback 
USING gin(to_tsvector('english', content));

CREATE INDEX IF NOT EXISTS knowledge_fallback_title_idx ON knowledge_fallback 
USING gin(to_tsvector('english', title));

-- 创建更新时间触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为知识库表添加更新时间触发器
CREATE TRIGGER update_knowledge_base_updated_at 
    BEFORE UPDATE ON knowledge_base 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_knowledge_fallback_updated_at 
    BEFORE UPDATE ON knowledge_fallback 
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- 行级安全策略 (RLS)
ALTER TABLE knowledge_base ENABLE ROW LEVEL SECURITY;
ALTER TABLE knowledge_fallback ENABLE ROW LEVEL SECURITY;

-- 允许所有认证用户读取知识库
CREATE POLICY "Allow authenticated users to read knowledge_base" ON knowledge_base
    FOR SELECT USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated users to read knowledge_fallback" ON knowledge_fallback
    FOR SELECT USING (auth.role() = 'authenticated');

-- 允许所有认证用户插入知识库
CREATE POLICY "Allow authenticated users to insert knowledge_base" ON knowledge_base
    FOR INSERT WITH CHECK (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated users to insert knowledge_fallback" ON knowledge_fallback
    FOR INSERT WITH CHECK (auth.role() = 'authenticated');

-- 允许所有认证用户更新知识库
CREATE POLICY "Allow authenticated users to update knowledge_base" ON knowledge_base
    FOR UPDATE USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated users to update knowledge_fallback" ON knowledge_fallback
    FOR UPDATE USING (auth.role() = 'authenticated');

-- 允许所有认证用户删除知识库
CREATE POLICY "Allow authenticated users to delete knowledge_base" ON knowledge_base
    FOR DELETE USING (auth.role() = 'authenticated');

CREATE POLICY "Allow authenticated users to delete knowledge_fallback" ON knowledge_fallback
    FOR DELETE USING (auth.role() = 'authenticated');

-- 创建向量搜索函数 (需要向量扩展)
/*
CREATE OR REPLACE FUNCTION search_knowledge_by_embedding(
    query_embedding vector(1536),
    match_threshold float DEFAULT 0.7,
    match_count int DEFAULT 5
)
RETURNS TABLE (
    id uuid,
    title text,
    content text,
    metadata jsonb,
    similarity float
)
LANGUAGE sql STABLE
AS $$
    SELECT
        knowledge_base.id,
        knowledge_base.title,
        knowledge_base.content,
        knowledge_base.metadata,
        1 - (knowledge_base.embedding <=> query_embedding) AS similarity
    FROM knowledge_base
    WHERE 1 - (knowledge_base.embedding <=> query_embedding) > match_threshold
    ORDER BY knowledge_base.embedding <=> query_embedding
    LIMIT match_count;
$$;
*/

-- 创建文本搜索函数 (备用方案)
CREATE OR REPLACE FUNCTION search_knowledge_by_text(
    search_query text,
    match_count int DEFAULT 5
)
RETURNS TABLE (
    id uuid,
    title text,
    content text,
    metadata text,
    rank float
)
LANGUAGE sql STABLE
AS $$
    SELECT
        knowledge_fallback.id,
        knowledge_fallback.title,
        knowledge_fallback.content,
        knowledge_fallback.metadata,
        ts_rank(to_tsvector('english', knowledge_fallback.content), plainto_tsquery('english', search_query)) AS rank
    FROM knowledge_fallback
    WHERE to_tsvector('english', knowledge_fallback.content) @@ plainto_tsquery('english', search_query)
       OR knowledge_fallback.title ILIKE '%' || search_query || '%'
       OR knowledge_fallback.content ILIKE '%' || search_query || '%'
    ORDER BY rank DESC, knowledge_fallback.created_at DESC
    LIMIT match_count;
$$;