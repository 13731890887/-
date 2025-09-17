-- 心理健康问答系统数据库表结构

-- 患者/来电者信息表
CREATE TABLE IF NOT EXISTS callers (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    phone_number TEXT UNIQUE NOT NULL,
    name TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 为phone_number字段创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_callers_phone_number ON callers(phone_number);

-- 通话记录表
CREATE TABLE IF NOT EXISTS call_records (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    caller_id UUID REFERENCES callers(id) ON DELETE CASCADE,
    call_date TIMESTAMPTZ NOT NULL,
    symptoms_summary TEXT,
    advice_summary TEXT,
    full_record_text TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 为caller_id字段创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_call_records_caller_id ON call_records(caller_id);
CREATE INDEX IF NOT EXISTS idx_call_records_call_date ON call_records(call_date);

-- 创建更新updated_at字段的触发器函数
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 为callers表创建触发器
CREATE TRIGGER update_callers_updated_at 
    BEFORE UPDATE ON callers 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- 启用行级安全策略（RLS）
ALTER TABLE callers ENABLE ROW LEVEL SECURITY;
ALTER TABLE call_records ENABLE ROW LEVEL SECURITY;

-- 创建基本的安全策略（允许所有操作，实际部署时应根据需要调整）
CREATE POLICY "Allow all operations on callers" ON callers FOR ALL USING (true);
CREATE POLICY "Allow all operations on call_records" ON call_records FOR ALL USING (true);

-- 对话记录结构化数据存储表
CREATE TABLE IF NOT EXISTS conversation_records (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    caller_phone TEXT,
    conversation_text TEXT NOT NULL,
    structured_data JSONB,
    processing_method TEXT DEFAULT 'ai_agent_2',
    processed_at TIMESTAMPTZ DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 创建索引以提高查询性能
CREATE INDEX IF NOT EXISTS idx_conversation_records_caller_phone ON conversation_records(caller_phone);
CREATE INDEX IF NOT EXISTS idx_conversation_records_processed_at ON conversation_records(processed_at);
CREATE INDEX IF NOT EXISTS idx_conversation_records_processing_method ON conversation_records(processing_method);

-- 为structured_data字段创建GIN索引以支持JSON查询
CREATE INDEX IF NOT EXISTS idx_conversation_records_structured_data ON conversation_records USING GIN (structured_data);

-- 为conversation_records表创建触发器
CREATE TRIGGER update_conversation_records_updated_at 
    BEFORE UPDATE ON conversation_records 
    FOR EACH ROW 
    EXECUTE FUNCTION update_updated_at_column();

-- 启用行级安全策略
ALTER TABLE conversation_records ENABLE ROW LEVEL SECURITY;

-- 创建安全策略
CREATE POLICY "Allow all operations on conversation_records" ON conversation_records FOR ALL USING (true);

-- 添加注释
COMMENT ON TABLE conversation_records IS '对话记录结构化数据存储表';
COMMENT ON COLUMN conversation_records.caller_phone IS '来电者电话号码';
COMMENT ON COLUMN conversation_records.conversation_text IS '原始对话文本';
COMMENT ON COLUMN conversation_records.structured_data IS '智能体处理后的结构化数据(JSON格式)';
COMMENT ON COLUMN conversation_records.processing_method IS '处理方法(ai_agent_2等)';
COMMENT ON COLUMN conversation_records.processed_at IS '处理时间';
CREATE POLICY "Allow all operations on call_records" ON call_records FOR ALL USING (true);