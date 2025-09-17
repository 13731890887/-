#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查数据库表结构脚本
"""

import os
from dotenv import load_dotenv
import psycopg2

def check_database_tables():
    """检查数据库表结构"""
    
    load_dotenv()
    
    # 获取数据库连接信息
    db_url = os.getenv('SUPABASE_DB_URL')
    if not db_url:
        print('❌ 数据库连接URL未配置')
        return False
    
    try:
        print('🔍 连接数据库...')
        conn = psycopg2.connect(db_url)
        cursor = conn.cursor()
        
        # 检查所有表
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            ORDER BY table_name;
        """)
        
        all_tables = cursor.fetchall()
        print('📊 当前数据库中的所有表:')
        if all_tables:
            for table in all_tables:
                print(f'  ✅ {table[0]}')
        else:
            print('  ❌ 未找到任何表')
        
        print()
        
        # 检查向量相关表
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public' 
            AND table_name IN ('knowledge_base', 'knowledge_fallback')
            ORDER BY table_name;
        """)
        
        vector_tables = cursor.fetchall()
        print('📚 向量相关表:')
        if vector_tables:
            for table in vector_tables:
                print(f'  ✅ {table[0]}')
        else:
            print('  ❌ 未找到向量相关表')
        
        print()
        
        # 检查向量扩展是否可用
        cursor.execute("""
            SELECT EXISTS(
                SELECT 1 FROM pg_extension WHERE extname = 'vector'
            );
        """)
        
        vector_enabled = cursor.fetchone()[0]
        print(f'🔧 向量扩展状态: {"已启用" if vector_enabled else "未启用"}')
        
        # 如果有knowledge_base表，检查其结构
        if any(table[0] == 'knowledge_base' for table in vector_tables):
            print('\n📋 knowledge_base表结构:')
            cursor.execute("""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_name = 'knowledge_base'
                ORDER BY ordinal_position;
            """)
            
            columns = cursor.fetchall()
            for col in columns:
                print(f'  - {col[0]}: {col[1]} ({"可空" if col[2] == "YES" else "非空"})')
        
        # 如果有knowledge_fallback表，检查其结构
        if any(table[0] == 'knowledge_fallback' for table in vector_tables):
            print('\n📋 knowledge_fallback表结构:')
            cursor.execute("""
                SELECT column_name, data_type, is_nullable
                FROM information_schema.columns
                WHERE table_name = 'knowledge_fallback'
                ORDER BY ordinal_position;
            """)
            
            columns = cursor.fetchall()
            for col in columns:
                print(f'  - {col[0]}: {col[1]} ({"可空" if col[2] == "YES" else "非空"})')
        
        cursor.close()
        conn.close()
        
        return len(vector_tables) > 0
        
    except Exception as e:
        print(f'❌ 数据库连接失败: {e}')
        return False

if __name__ == "__main__":
    check_database_tables()