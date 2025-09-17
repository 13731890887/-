#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试电话查询功能
"""

import sqlite3
import json
from datetime import datetime

def test_phone_query(phone_number):
    """测试电话查询功能"""
    db_path = 'health_consultation.db'
    
    try:
        # 连接数据库
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        print(f"🔍 查询电话号码: {phone_number}")
        print("=" * 50)
        
        # 查询来电者信息
        cursor.execute("SELECT * FROM callers WHERE phone = ?", (phone_number,))
        caller_info = cursor.fetchone()
        
        if not caller_info:
            print("❌ 未找到该电话号码的来电者信息")
            return
        
        print("📞 来电者信息:")
        print(f"   ID: {caller_info[0]}")
        print(f"   姓名: {caller_info[1]}")
        print(f"   电话: {caller_info[2]}")
        print(f"   年龄: {caller_info[3]}")
        print(f"   性别: {caller_info[4]}")
        print(f"   地址: {caller_info[5]}")
        print(f"   创建时间: {caller_info[6]}")
        print()
        
        # 查询通话记录
        cursor.execute("""
            SELECT * FROM call_records 
            WHERE caller_phone = ? 
            ORDER BY call_date DESC
        """, (phone_number,))
        
        call_records = cursor.fetchall()
        
        if call_records:
            print(f"📋 通话记录 (共{len(call_records)}条):")
            print("-" * 50)
            
            for i, record in enumerate(call_records, 1):
                print(f"记录 {i}:")
                print(f"   通话日期: {record[2]}")
                print(f"   症状描述: {record[3]}")
                print(f"   建议: {record[4]}")
                print(f"   通话时长: {record[6]}秒")
                print(f"   创建时间: {record[7]}")
                
                # 显示对话内容的前200个字符
                if record[5]:
                    conversation = record[5][:200] + "..." if len(record[5]) > 200 else record[5]
                    print(f"   对话摘要: {conversation}")
                print()
        else:
            print("📋 暂无通话记录")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 查询失败: {e}")

def test_all_phones():
    """测试所有电话号码"""
    db_path = 'health_consultation.db'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # 获取所有电话号码
        cursor.execute("SELECT phone FROM callers")
        phones = cursor.fetchall()
        
        print("📱 数据库中的所有电话号码:")
        for phone in phones:
            print(f"   {phone[0]}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ 获取电话号码失败: {e}")

if __name__ == "__main__":
    print("🚀 开始测试电话查询功能...")
    print()
    
    # 先显示所有电话号码
    test_all_phones()
    print()
    
    # 测试具体的电话号码
    test_phones = [
        "13812345678",  # 张小明
        "13987654321",  # 李小红
        "15612345678",  # 王大华
        "18812345678",  # 陈小丽
        "13712345678"   # 刘建国
    ]
    
    for phone in test_phones:
        test_phone_query(phone)
        print("=" * 60)
        print()