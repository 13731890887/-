#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能体状态检查脚本
"""

from tencent_ai_client import ai_client
import json

def check_ai_status():
    """检查智能体客户端状态"""
    print('🔍 检查智能体客户端状态')
    print('='*50)

    if ai_client:
        print('✅ 智能体客户端已初始化')
        print(f'📡 API URL: {ai_client.api_url}')
        print(f'🔑 查询智能体密钥: {"已配置" if ai_client.query_bot_key else "未配置"}')
        print(f'🔑 分析智能体密钥: {"已配置" if ai_client.analysis_bot_key else "未配置"}')
        print(f'🔑 结构化智能体密钥: {"已配置" if ai_client.structured_bot_key else "未配置"}')
        
        # 测试简单查询
        print('\n🧪 测试简单查询...')
        try:
            response = ai_client.query_knowledge_base('你好')
            print(f'📥 响应类型: {type(response)}')
            print(f'📥 响应内容: {json.dumps(response, indent=2, ensure_ascii=False)}')
            
            if 'error' in response:
                print('❌ 查询返回错误')
                return False
            else:
                print('✅ 查询成功')
                return True
                
        except Exception as e:
            print(f'❌ 查询失败: {e}')
            return False
    else:
        print('❌ 智能体客户端未初始化')
        return False

def test_all_agents():
    """测试所有智能体功能"""
    print('\n🧪 测试所有智能体功能')
    print('='*50)
    
    if not ai_client:
        print('❌ 智能体客户端未初始化')
        return
    
    # 测试查询智能体
    print('\n1️⃣ 测试查询智能体...')
    try:
        response = ai_client.query_knowledge_base('什么是焦虑症？')
        print(f'   响应: {response.get("content", "无内容")[:100]}...')
        print('   ✅ 查询智能体正常')
    except Exception as e:
        print(f'   ❌ 查询智能体失败: {e}')
    
    # 测试分析智能体
    print('\n2️⃣ 测试分析智能体...')
    test_conversation = """
    联络员：您好，这里是健康咨询热线。
    来电者：你好，我是张小明，手机号是13812345678。我最近几天一直头痛。
    联络员：建议您到医院检查。
    """
    try:
        response = ai_client.analyze_conversation(test_conversation)
        print(f'   响应: {response.get("content", "无内容")[:100]}...')
        
        # 提取数据
        extracted = ai_client.extract_analysis_data(response)
        print(f'   提取的手机号: {extracted.get("phone", "未提取到")}')
        print(f'   提取的姓名: {extracted.get("name", "未提取到")}')
        print('   ✅ 分析智能体正常')
    except Exception as e:
        print(f'   ❌ 分析智能体失败: {e}')
    
    # 测试结构化智能体
    print('\n3️⃣ 测试结构化智能体...')
    try:
        response = ai_client.process_structured_data(test_conversation)
        print(f'   响应: {response.get("content", "无内容")[:100]}...')
        print('   ✅ 结构化智能体正常')
    except Exception as e:
        print(f'   ❌ 结构化智能体失败: {e}')

if __name__ == "__main__":
    check_ai_status()
    test_all_agents()