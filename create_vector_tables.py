#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建向量数据库表结构脚本
"""

import os
from dotenv import load_dotenv
from supabase import create_client, Client

def create_vector_tables():
    """创建向量数据库表结构"""
    
    load_dotenv()
    
    # 获取Supabase配置
    supabase_url = os.getenv('SUPABASE_URL')
    supabase_key = os.getenv('SUPABASE_KEY')
    
    if not supabase_url or not supabase_key:
        print('❌ Supabase配置未完整设置')
        return False
    
    try:
        print('🔍 连接Supabase...')
        supabase: Client = create_client(supabase_url, supabase_key)
        
        # 检查是否已存在向量表
        print('📊 检查现有表结构...')
        
        # 创建知识库备用表 (不依赖向量扩展)
        create_fallback_table_sql = """
        CREATE TABLE IF NOT EXISTS knowledge_fallback (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            metadata TEXT DEFAULT '{}',
            chunk_index INTEGER DEFAULT 0,
            total_chunks INTEGER DEFAULT 1,
            created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
            updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
        );
        """
        
        print('📝 创建knowledge_fallback表...')
        result = supabase.rpc('exec_sql', {'sql': create_fallback_table_sql}).execute()
        print('✅ knowledge_fallback表创建成功')
        
        # 创建索引
        create_indexes_sql = """
        -- 为备用表创建全文搜索索引
        CREATE INDEX IF NOT EXISTS knowledge_fallback_content_idx ON knowledge_fallback 
        USING gin(to_tsvector('english', content));
        
        CREATE INDEX IF NOT EXISTS knowledge_fallback_title_idx ON knowledge_fallback 
        USING gin(to_tsvector('english', title));
        """
        
        print('📝 创建索引...')
        supabase.rpc('exec_sql', {'sql': create_indexes_sql}).execute()
        print('✅ 索引创建成功')
        
        # 创建更新时间触发器
        trigger_sql = """
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = NOW();
            RETURN NEW;
        END;
        $$ language 'plpgsql';
        
        CREATE TRIGGER IF NOT EXISTS update_knowledge_fallback_updated_at 
            BEFORE UPDATE ON knowledge_fallback 
            FOR EACH ROW 
            EXECUTE FUNCTION update_updated_at_column();
        """
        
        print('📝 创建触发器...')
        supabase.rpc('exec_sql', {'sql': trigger_sql}).execute()
        print('✅ 触发器创建成功')
        
        # 检查表是否创建成功
        print('\n📊 验证表结构...')
        tables_result = supabase.rpc('exec_sql', {
            'sql': """
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name = 'knowledge_fallback';
            """
        }).execute()
        
        if tables_result.data:
            print('✅ knowledge_fallback表验证成功')
            return True
        else:
            print('❌ 表创建验证失败')
            return False
            
    except Exception as e:
        print(f'❌ 创建表失败: {e}')
        return False

def insert_sample_data():
    """插入示例数据"""
    
    load_dotenv()
    
    supabase_url = os.getenv('SUPABASE_URL')
    supabase_key = os.getenv('SUPABASE_KEY')
    
    if not supabase_url or not supabase_key:
        print('❌ Supabase配置未完整设置')
        return False
    
    try:
        supabase: Client = create_client(supabase_url, supabase_key)
        
        # 示例心理健康知识数据
        sample_data = [
            {
                'title': '焦虑症的基本症状',
                'content': '焦虑症是一种常见的心理疾病，主要症状包括：持续的担心和恐惧、心跳加速、出汗、颤抖、呼吸困难、注意力难以集中等。患者常常对未来感到不安，担心可能发生的不良事件。',
                'metadata': '{"category": "anxiety", "severity": "general", "keywords": ["焦虑", "症状", "心理疾病"]}',
                'chunk_index': 0,
                'total_chunks': 1
            },
            {
                'title': '抑郁症的识别与应对',
                'content': '抑郁症的主要表现包括：持续的悲伤情绪、对日常活动失去兴趣、睡眠障碍、食欲改变、疲劳感、自我价值感低下、注意力不集中、有自杀念头等。如果这些症状持续两周以上，建议寻求专业帮助。',
                'metadata': '{"category": "depression", "severity": "serious", "keywords": ["抑郁", "情绪", "专业帮助"]}',
                'chunk_index': 0,
                'total_chunks': 1
            },
            {
                'title': '压力管理技巧',
                'content': '有效的压力管理方法包括：深呼吸练习、渐进性肌肉放松、冥想、规律运动、充足睡眠、合理安排时间、寻求社会支持、培养兴趣爱好等。学会识别压力源并采取适当的应对策略很重要。',
                'metadata': '{"category": "stress", "severity": "mild", "keywords": ["压力", "管理", "放松", "运动"]}',
                'chunk_index': 0,
                'total_chunks': 1
            },
            {
                'title': '睡眠障碍的改善方法',
                'content': '改善睡眠质量的方法：保持规律的作息时间、创造舒适的睡眠环境、避免睡前使用电子设备、限制咖啡因摄入、进行适度运动但避免睡前剧烈运动、学习放松技巧、如有必要寻求医疗帮助。',
                'metadata': '{"category": "sleep", "severity": "mild", "keywords": ["睡眠", "失眠", "作息", "环境"]}',
                'chunk_index': 0,
                'total_chunks': 1
            },
            {
                'title': '人际关系问题的处理',
                'content': '处理人际关系问题的建议：学会有效沟通、倾听他人观点、表达自己的需求和感受、设定合理边界、学会妥协和包容、寻求共同点、必要时寻求专业咨询师的帮助。',
                'metadata': '{"category": "relationships", "severity": "general", "keywords": ["人际关系", "沟通", "边界", "咨询"]}',
                'chunk_index': 0,
                'total_chunks': 1
            }
        ]
        
        print('📝 插入示例数据...')
        
        for data in sample_data:
            result = supabase.table('knowledge_fallback').insert(data).execute()
            print(f'✅ 插入数据: {data["title"]}')
        
        print(f'\n✅ 成功插入 {len(sample_data)} 条示例数据')
        return True
        
    except Exception as e:
        print(f'❌ 插入数据失败: {e}')
        return False

if __name__ == "__main__":
    print('🚀 开始创建向量数据库表结构...\n')
    
    # 创建表结构
    if create_vector_tables():
        print('\n🎉 表结构创建成功！')
        
        # 插入示例数据
        print('\n📚 开始插入示例数据...')
        if insert_sample_data():
            print('\n🎉 示例数据插入成功！')
        else:
            print('\n⚠️ 示例数据插入失败，但表结构已创建')
    else:
        print('\n❌ 表结构创建失败')