#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单的API测试脚本
"""

import requests
import json

def test_health():
    """测试健康检查"""
    try:
        response = requests.get("http://127.0.0.1:5000/api/health", timeout=5)
        print(f"健康检查 - 状态码: {response.status_code}")
        if response.status_code == 200:
            print(f"响应: {response.json()}")
        else:
            print(f"错误: {response.text}")
    except Exception as e:
        print(f"健康检查失败: {e}")

def test_home():
    """测试主页"""
    try:
        response = requests.get("http://127.0.0.1:5000/", timeout=5)
        print(f"主页访问 - 状态码: {response.status_code}")
        if response.status_code == 200:
            print("主页访问成功")
        else:
            print(f"错误: {response.text}")
    except Exception as e:
        print(f"主页访问失败: {e}")

def test_caller_api():
    """测试来电者API（使用SQLite数据库）"""
    # 测试获取来电者信息（这个API在当前代码中不存在，需要创建）
    phone = "13812345678"
    
    # 由于当前API是为Supabase设计的，我们需要创建一个适用于SQLite的版本
    print(f"注意: 当前API是为Supabase设计的，需要适配SQLite数据库")

if __name__ == "__main__":
    print("🚀 开始简单API测试...")
    print("=" * 50)
    
    test_health()
    print("-" * 30)
    
    test_home()
    print("-" * 30)
    
    test_caller_api()
    
    print("✅ 测试完成")