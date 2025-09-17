#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试智能体响应的脚本
"""

from tencent_ai_client import ai_client
import json

# 测试对话
test_conversation = """
联络员：您好，这里是健康咨询热线，请问有什么可以帮助您的？
来电者：你好，我是张小明，手机号是13812345678。我最近几天一直头痛，特别是早上起床的时候。
联络员：头痛持续多长时间了？有其他症状吗？
来电者：大概有一周了，有时候还会感到恶心，睡眠也不太好。
联络员：建议您尽快到医院神经内科就诊，可能需要做个头部CT检查。平时要保证充足睡眠，避免熬夜。
来电者：好的，谢谢您的建议。
通话时间：2024-01-15
"""

def debug_ai_response():
    """调试AI响应"""
    print("🔍 调试智能体响应")
    print("="*50)
    
    if not ai_client:
        print("❌ 智能体客户端未初始化")
        return
    
    try:
        print("📤 发送对话给智能体...")
        ai_response = ai_client.analyze_conversation(test_conversation)
        
        print("📥 智能体原始响应:")
        print(json.dumps(ai_response, indent=2, ensure_ascii=False))
        
        print("\n🔧 提取数据...")
        extracted_data = ai_client.extract_analysis_data(ai_response)
        
        print("📋 提取的数据:")
        for key, value in extracted_data.items():
            print(f"   {key}: '{value}'")
        
        # 验证手机号
        phone = extracted_data.get('phone', '')
        print(f"\n📞 手机号验证:")
        print(f"   原始值: '{phone}'")
        print(f"   长度: {len(phone)}")
        print(f"   是否为数字: {phone.isdigit()}")
        print(f"   是否为11位: {len(phone) == 11}")
        
    except Exception as e:
        print(f"❌ 发生错误: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_ai_response()