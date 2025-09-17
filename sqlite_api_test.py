#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SQLite数据库API测试脚本
直接测试数据库功能，不依赖Flask应用
"""

import sqlite3
import json
from datetime import datetime

def connect_db():
    """连接SQLite数据库"""
    return sqlite3.connect('health_consultation.db')

def test_phone_query(phone):
    """测试电话查询功能"""
    print(f"\n🔍 测试电话查询: {phone}")
    print("-" * 40)
    
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # 查询来电者信息
        cursor.execute("SELECT * FROM callers WHERE phone = ?", (phone,))
        caller = cursor.fetchone()
        
        if caller:
            print(f"✅ 找到来电者信息:")
            print(f"   ID: {caller[0]}")
            print(f"   姓名: {caller[1]}")
            print(f"   电话: {caller[2]}")
            print(f"   年龄: {caller[3] if caller[3] else 'N/A'}")
            print(f"   性别: {caller[4] if caller[4] else 'N/A'}")
            print(f"   地址: {caller[5] if caller[5] else 'N/A'}")
            
            # 查询通话记录
            cursor.execute("SELECT * FROM call_records WHERE caller_phone = ?", (phone,))
            records = cursor.fetchall()
            
            print(f"\n📞 通话记录 ({len(records)} 条):")
            for i, record in enumerate(records, 1):
                print(f"   记录 {i}:")
                print(f"     ID: {record[0]}")
                print(f"     通话日期: {record[2] if len(record) > 2 else 'N/A'}")
                print(f"     症状: {record[3] if len(record) > 3 else 'N/A'}")
                print(f"     建议: {record[4] if len(record) > 4 else 'N/A'}")
                if len(record) > 5 and record[5]:
                    print(f"     对话记录: {record[5][:100]}...")
                print()
        else:
            print(f"❌ 未找到电话号码 {phone} 的记录")
            
    except Exception as e:
        print(f"❌ 查询失败: {e}")
    finally:
        conn.close()

def test_create_caller(name, phone, age=None, gender=None, location=None):
    """测试创建来电者"""
    print(f"\n➕ 测试创建来电者: {name} ({phone})")
    print("-" * 40)
    
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # 检查是否已存在
        cursor.execute("SELECT id FROM callers WHERE phone = ?", (phone,))
        existing = cursor.fetchone()
        
        if existing:
            print(f"⚠️  来电者已存在，ID: {existing[0]}")
            return existing[0]
        
        # 创建新来电者（根据实际表结构）
        cursor.execute("""
            INSERT INTO callers (name, phone, age, gender, location, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (name, phone, age, gender, location, datetime.now().isoformat(), datetime.now().isoformat()))
        
        caller_id = cursor.lastrowid
        conn.commit()
        
        print(f"✅ 成功创建来电者，ID: {caller_id}")
        return caller_id
        
    except Exception as e:
        print(f"❌ 创建失败: {e}")
        return None
    finally:
        conn.close()

def test_create_call_record(caller_phone, symptoms, suggestion, call_date=None):
    """测试创建通话记录"""
    print(f"\n📝 测试创建通话记录: {caller_phone}")
    print("-" * 40)
    
    if not call_date:
        call_date = datetime.now().strftime('%Y-%m-%d')
    
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # 创建通话记录（根据实际表结构）
        conversation_text = f"来电者症状: {symptoms}\n建议: {suggestion}\n通话日期: {call_date}"
        
        cursor.execute("""
            INSERT INTO call_records (caller_phone, call_date, symptoms, suggestion, conversation_text, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (caller_phone, call_date, symptoms, suggestion, conversation_text, datetime.now().isoformat()))
        
        record_id = cursor.lastrowid
        conn.commit()
        
        print(f"✅ 成功创建通话记录，ID: {record_id}")
        return record_id
        
    except Exception as e:
        print(f"❌ 创建失败: {e}")
        return None
    finally:
        conn.close()

def show_all_data():
    """显示所有数据"""
    print("\n📊 数据库概览")
    print("=" * 50)
    
    conn = connect_db()
    cursor = conn.cursor()
    
    try:
        # 显示来电者统计
        cursor.execute("SELECT COUNT(*) FROM callers")
        caller_count = cursor.fetchone()[0]
        print(f"来电者总数: {caller_count}")
        
        # 显示通话记录统计
        cursor.execute("SELECT COUNT(*) FROM call_records")
        record_count = cursor.fetchone()[0]
        print(f"通话记录总数: {record_count}")
        
        # 显示最近的来电者
        cursor.execute("SELECT name, phone FROM callers ORDER BY created_at DESC LIMIT 5")
        recent_callers = cursor.fetchall()
        print(f"\n最近的来电者:")
        for caller in recent_callers:
            print(f"  - {caller[0]} ({caller[1]})")
            
    except Exception as e:
        print(f"❌ 查询失败: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    print("🚀 SQLite数据库功能测试")
    print("=" * 50)
    
    # 显示数据库概览
    show_all_data()
    
    # 测试现有数据查询
    test_phones = ["13812345678", "15987654321", "18612345678", "13987654321", "15612345678"]
    
    for phone in test_phones:
        test_phone_query(phone)
    
    # 测试创建新数据
    print("\n" + "=" * 50)
    print("🧪 测试创建新数据")
    
    # 创建测试来电者
    test_caller_id = test_create_caller("测试用户", "13999999999", 30, "男", "北京市")
    
    if test_caller_id:
        # 创建测试通话记录
        test_create_call_record("13999999999", "头痛、发热", "建议就医检查", "2024-01-18")
        
        # 查询新创建的数据
        test_phone_query("13999999999")
    
    print("\n✅ 测试完成")