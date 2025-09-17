#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能体对话分析接口测试脚本
测试 /api/analyze-conversation 接口的功能
"""

import requests
import json
import time
from datetime import datetime

# 配置
BASE_URL = "http://127.0.0.1:5000"
API_ENDPOINT = f"{BASE_URL}/api/analyze-conversation"

# 测试数据 - 模拟真实的联络员对话记录
TEST_CONVERSATIONS = [
    {
        "name": "测试案例1 - 头痛咨询",
        "conversation_text": """
联络员：您好，这里是健康咨询热线，请问有什么可以帮助您的？
来电者：你好，我是张小明，手机号是13812345678。我最近几天一直头痛，特别是早上起床的时候。
联络员：头痛持续多长时间了？有其他症状吗？
来电者：大概有一周了，有时候还会感到恶心，睡眠也不太好。
联络员：建议您尽快到医院神经内科就诊，可能需要做个头部CT检查。平时要保证充足睡眠，避免熬夜。
来电者：好的，谢谢您的建议。
通话时间：2024-01-15
        """
    },
    {
        "name": "测试案例2 - 胃痛咨询",
        "conversation_text": """
联络员：健康咨询热线，您好！
来电者：医生您好，我叫李华，电话15987654321。我胃痛已经三天了，吃什么都不舒服。
联络员：胃痛的具体位置在哪里？是持续性疼痛还是间歇性的？
来电者：就是胃部这里，一阵一阵的疼，特别是饭后更严重。
联络员：建议您暂时清淡饮食，避免辛辣刺激食物。如果疼痛持续或加重，请及时到消化内科就诊。
来电者：明白了，谢谢医生。
日期：2024-01-16
        """
    },
    {
        "name": "测试案例3 - 发烧咨询",
        "conversation_text": """
联络员：您好，健康咨询服务。
来电者：你好，我是王小红，手机18612345678。我孩子发烧了，体温38.5度，该怎么办？
联络员：孩子多大了？除了发烧还有其他症状吗？
来电者：5岁了，还有点咳嗽，精神状态还可以。
联络员：建议物理降温，多喝水，密切观察体温变化。如果体温超过39度或持续不退，请立即就医。
来电者：好的，我知道了，谢谢。
时间：2024-01-17
        """
    }
]

def print_separator(title=""):
    """打印分隔线"""
    print("\n" + "="*60)
    if title:
        print(f" {title} ")
        print("="*60)

def test_api_call(conversation_data):
    """测试单个API调用"""
    print(f"\n🧪 测试: {conversation_data['name']}")
    print("-" * 40)
    
    # 准备请求数据
    payload = {
        "conversation_text": conversation_data["conversation_text"]
    }
    
    try:
        # 发送请求
        print("📤 发送请求...")
        start_time = time.time()
        
        response = requests.post(
            API_ENDPOINT,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        end_time = time.time()
        response_time = round(end_time - start_time, 2)
        
        print(f"⏱️  响应时间: {response_time}秒")
        print(f"📊 状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("✅ 请求成功!")
            print("\n📋 提取的数据:")
            print(f"   📞 手机号: {result.get('phone', 'N/A')}")
            print(f"   👤 姓名: {result.get('name', 'N/A')}")
            print(f"   📅 通话日期: {result.get('call_date', 'N/A')}")
            print(f"   🏥 症状: {result.get('symptoms', 'N/A')}")
            print(f"   💡 建议: {result.get('suggestion', 'N/A')}")
            print(f"   🆔 来电者ID: {result.get('caller_id', 'N/A')}")
            print(f"   📝 通话记录ID: {result.get('call_record_id', 'N/A')}")
            
            return True, result
        else:
            print(f"❌ 请求失败: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   错误信息: {error_data.get('error', 'Unknown error')}")
            except:
                print(f"   响应内容: {response.text}")
            return False, None
            
    except requests.exceptions.Timeout:
        print("⏰ 请求超时")
        return False, None
    except requests.exceptions.ConnectionError:
        print("🔌 连接错误 - 请确保服务器正在运行")
        return False, None
    except Exception as e:
        print(f"❌ 发生错误: {str(e)}")
        return False, None

def test_server_health():
    """测试服务器健康状态"""
    print("🏥 检查服务器健康状态...")
    try:
        response = requests.get(BASE_URL, timeout=5)
        if response.status_code == 200:
            print("✅ 服务器运行正常")
            return True
        else:
            print(f"⚠️  服务器响应异常: {response.status_code}")
            return False
    except:
        print("❌ 无法连接到服务器")
        return False

def main():
    """主测试函数"""
    print_separator("智能体对话分析接口测试")
    print(f"🚀 开始测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🌐 测试地址: {API_ENDPOINT}")
    
    # 检查服务器状态
    if not test_server_health():
        print("\n❌ 服务器不可用，请先启动服务器")
        return
    
    # 执行测试
    success_count = 0
    total_tests = len(TEST_CONVERSATIONS)
    results = []
    
    print_separator("开始API测试")
    
    for i, conversation in enumerate(TEST_CONVERSATIONS, 1):
        print(f"\n📍 进度: {i}/{total_tests}")
        success, result = test_api_call(conversation)
        
        if success:
            success_count += 1
            results.append(result)
        
        # 测试间隔
        if i < total_tests:
            print("\n⏳ 等待2秒后继续下一个测试...")
            time.sleep(2)
    
    # 测试总结
    print_separator("测试总结")
    print(f"📊 总测试数: {total_tests}")
    print(f"✅ 成功数: {success_count}")
    print(f"❌ 失败数: {total_tests - success_count}")
    print(f"📈 成功率: {(success_count/total_tests)*100:.1f}%")
    
    if results:
        print("\n📋 成功测试的数据摘要:")
        for i, result in enumerate(results, 1):
            print(f"   {i}. {result.get('name', 'N/A')} - {result.get('phone', 'N/A')}")
    
    print(f"\n🏁 测试完成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 建议下一步操作
    if success_count > 0:
        print("\n💡 建议:")
        print("   1. 检查数据库中是否正确创建了来电者和通话记录")
        print("   2. 验证提取的数据是否准确")
        print("   3. 测试边界情况和异常输入")
    
    return success_count == total_tests

if __name__ == "__main__":
    try:
        success = main()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  测试被用户中断")
        exit(1)
    except Exception as e:
        print(f"\n❌ 测试过程中发生未预期的错误: {str(e)}")
        exit(1)