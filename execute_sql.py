#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
执行SQL脚本插入模拟数据
"""

import sqlite3
import os

def execute_sql_file():
    """执行SQL文件插入模拟数据"""
    db_path = 'health_consultation.db'
    sql_file = 'insert_mock_data.sql'
    
    if not os.path.exists(sql_file):
        print(f"❌ SQL文件不存在: {sql_file}")
        return False
    
    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 读取SQL文件
        with open(sql_file, 'r', encoding='utf-8') as f:
            sql_content = f.read()
        
        # 分割SQL语句（简单处理）
        sql_statements = []
        current_statement = ""
        
        for line in sql_content.split('\n'):
            line = line.strip()
            if line.startswith('--') or not line:
                continue
            
            current_statement += line + " "
            
            if line.endswith(';'):
                sql_statements.append(current_statement.strip())
                current_statement = ""
        
        # 执行SQL语句
        success_count = 0
        for i, statement in enumerate(sql_statements):
            try:
                if statement.upper().startswith('SELECT'):
                    # 执行查询语句
                    cursor.execute(statement)
                    results = cursor.fetchall()
                    if results:
                        print(f"📋 查询结果 {i+1}:")
                        for row in results:
                            print(f"   {row}")
                else:
                    # 执行插入语句
                    cursor.execute(statement)
                    print(f"✅ 执行成功: {statement[:50]}...")
                success_count += 1
            except Exception as e:
                print(f"❌ 执行失败: {statement[:50]}...")
                print(f"   错误: {str(e)}")
        
        # 提交事务
        conn.commit()
        print(f"\n🎉 成功执行 {success_count} 条SQL语句")
        
        # 验证数据
        print("\n📊 验证插入的数据:")
        cursor.execute("SELECT COUNT(*) FROM callers")
        caller_count = cursor.fetchone()[0]
        print(f"   来电者数量: {caller_count}")
        
        cursor.execute("SELECT COUNT(*) FROM call_records")
        record_count = cursor.fetchone()[0]
        print(f"   通话记录数量: {record_count}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ 数据库操作失败: {str(e)}")
        return False

if __name__ == "__main__":
    print("🚀 开始执行SQL脚本...")
    success = execute_sql_file()
    if success:
        print("✅ 模拟数据插入完成！")
    else:
        print("❌ 模拟数据插入失败！")