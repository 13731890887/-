#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
详细的智能体功能测试脚本
"""

from tencent_ai_client import ai_client
import json
import re

def test_knowledge_query():
    """测试知识库查询功能"""
    print('\n🧪 测试知识库查询功能')
    print('='*50)
    
    test_questions = [
        "什么是抑郁症？",
        "焦虑症的症状有哪些？",
        "如何缓解压力？"
    ]
    
    for i, question in enumerate(test_questions, 1):
        print(f'\n{i}. 测试问题: {question}')
        try:
            response = ai_client.query_knowledge_base(question)
            content = response.get('content', '')
            
            print(f'   响应长度: {len(content)} 字符')
            if content:
                print(f'   响应内容: {content[:100]}...')
                print('   ✅ 查询成功')
            else:
                print('   ⚠️ 响应内容为空')
                
        except Exception as e:
            print(f'   ❌ 查询失败: {e}')

def test_conversation_analysis():
    """测试对话分析功能"""
    print('\n🧪 测试对话分析功能')
    print('='*50)
    
    test_conversations = [
        {
            "name": "标准对话",
            "text": """
联络员：您好，这里是健康咨询热线。
来电者：你好，我是张小明，手机号是13812345678。我最近几天一直头痛，还有点失眠。
联络员：建议您到医院神经科检查一下，可能是压力导致的。
来电者：好的，谢谢。
            """
        },
        {
            "name": "复杂对话",
            "text": """
联络员：您好，这里是心理健康热线。
来电者：我是李小红，电话15987654321。最近工作压力很大，经常焦虑，晚上睡不着觉。
联络员：您的情况可能是焦虑症的表现，建议您可以尝试一些放松技巧，如深呼吸、冥想等。
来电者：我试过了，但是效果不明显。
联络员：那建议您到专业的心理科就诊，可能需要专业的心理治疗。
            """
        }
    ]
    
    for i, conv in enumerate(test_conversations, 1):
        print(f'\n{i}. 测试对话: {conv["name"]}')
        try:
            # 调用分析智能体
            response = ai_client.analyze_conversation(conv["text"])
            content = response.get('content', '')
            
            print(f'   原始响应长度: {len(content)} 字符')
            if content:
                print(f'   原始响应: {content[:200]}...')
            
            # 提取结构化数据
            extracted = ai_client.extract_analysis_data(response)
            
            print(f'   提取的数据:')
            print(f'     姓名: {extracted.get("name", "未提取到")}')
            print(f'     手机号: {extracted.get("phone", "未提取到")}')
            print(f'     症状: {extracted.get("symptoms", "未提取到")}')
            print(f'     建议: {extracted.get("suggestion", "未提取到")}')
            
            # 验证手机号
            phone = extracted.get('phone', '')
            if phone and len(phone) == 11 and phone.isdigit():
                print('   ✅ 手机号提取正确')
            else:
                print(f'   ❌ 手机号提取有问题: {phone}')
                
        except Exception as e:
            print(f'   ❌ 分析失败: {e}')

def test_structured_processing():
    """测试结构化数据处理功能"""
    print('\n🧪 测试结构化数据处理功能')
    print('='*50)
    
    test_text = """
联络员：您好，这里是健康咨询热线。
来电者：你好，我是王小华，手机号是13611112222。我最近总是感到心慌，胸闷，特别是晚上的时候。
联络员：您这种情况多长时间了？
来电者：大概有两个星期了，我担心是心脏病。
联络员：建议您先到医院心内科检查一下，排除器质性疾病。同时要注意休息，避免熬夜。
    """
    
    try:
        response = ai_client.process_structured_data(test_text)
        content = response.get('content', '')
        
        print(f'   响应长度: {len(content)} 字符')
        if content:
            print(f'   响应内容: {content[:300]}...')
            print('   ✅ 结构化处理成功')
        else:
            print('   ⚠️ 响应内容为空')
            
    except Exception as e:
        print(f'   ❌ 结构化处理失败: {e}')

def test_api_endpoints():
    """测试API端点"""
    print('\n🧪 测试API端点')
    print('='*50)
    
    import requests
    
    base_url = "http://127.0.0.1:5000"
    
    # 测试知识库查询API
    print('\n1. 测试知识库查询API')
    try:
        response = requests.post(
            f"{base_url}/api/query-ai-with-knowledge",
            json={"question": "什么是抑郁症？"},
            timeout=30
        )
        print(f'   状态码: {response.status_code}')
        if response.status_code == 200:
            data = response.json()
            print(f'   知识库条目数: {data.get("knowledge_count", 0)}')
            print(f'   是否使用知识库: {data.get("knowledge_used", False)}')
            print(f'   响应长度: {len(data.get("response", ""))} 字符')
            print('   ✅ API调用成功')
        else:
            print(f'   ❌ API调用失败: {response.text}')
    except Exception as e:
        print(f'   ❌ API调用异常: {e}')
    
    # 测试对话分析API
    print('\n2. 测试对话分析API')
    test_conversation = """
联络员：您好，这里是健康咨询热线。
来电者：你好，我是张三，手机号是13812345678。我最近几天一直头痛。
联络员：建议您到医院检查。
    """
    
    try:
        response = requests.post(
            f"{base_url}/api/analyze-conversation",
            json={
                "conversation_text": test_conversation,
                "caller_phone": "13812345678"
            },
            timeout=30
        )
        print(f'   状态码: {response.status_code}')
        if response.status_code == 200:
            data = response.json()
            print(f'   记录ID: {data.get("record_id", "无")}')
            print(f'   来电者ID: {data.get("caller_id", "无")}')
            print('   ✅ API调用成功')
        else:
            print(f'   ❌ API调用失败: {response.text}')
    except Exception as e:
        print(f'   ❌ API调用异常: {e}')

if __name__ == "__main__":
    print('🔍 开始详细的智能体功能测试')
    print('='*60)
    
    if not ai_client:
        print('❌ 智能体客户端未初始化')
        exit(1)
    
    test_knowledge_query()
    test_conversation_analysis()
    test_structured_processing()
    test_api_endpoints()
    
    print('\n✅ 所有测试完成')