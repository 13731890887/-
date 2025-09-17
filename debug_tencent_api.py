import os
import json
import requests
from dotenv import load_dotenv
import uuid
import time

# 加载环境变量
load_dotenv()

def test_tencent_api():
    """测试腾讯智能体API"""
    
    # 获取配置
    api_url = os.getenv('TENCENT_API_URL')
    query_bot_key = os.getenv('TENCENT_BOT_APP_KEY_QUERY')
    analysis_bot_key = os.getenv('TENCENT_BOT_APP_KEY_ANALYSIS')
    structured_bot_key = os.getenv('TENCENT_BOT_APP_KEY_STRUCTURED')
    
    print('🔍 腾讯智能体API调试')
    print(f'API URL: {api_url}')
    print(f'查询智能体密钥: {"已配置" if query_bot_key else "未配置"}')
    print(f'分析智能体密钥: {"已配置" if analysis_bot_key else "未配置"}')
    print(f'结构化智能体密钥: {"已配置" if structured_bot_key else "未配置"}')
    print()
    
    if not query_bot_key:
        print('❌ 查询智能体密钥未配置')
        return
    
    # 测试查询智能体 - 使用正确的参数格式
    session_id = f"debug_session_{int(time.time())}"
    
    payload = {
        "bot_app_key": query_bot_key,
        "session_id": session_id,
        "visitor_biz_id": f"debug_user_{int(time.time())}",
        "content": "你好",
        "streaming_throttle": 2,
        "incremental": True
    }
    
    headers = {
        'Content-Type': 'application/json'
    }
    
    print(f'📤 发送请求到: {api_url}')
    print(f'📦 请求载荷: {json.dumps(payload, ensure_ascii=False, indent=2)}')
    print()
    
    try:
        response = requests.post(api_url, json=payload, headers=headers, stream=True)
        print(f'📊 响应状态码: {response.status_code}')
        print(f'📋 响应头: {dict(response.headers)}')
        print()
        
        if response.status_code == 200:
            print('📥 SSE响应流:')
            print('=' * 50)
            
            content_parts = []
            line_count = 0
            
            for line in response.iter_lines(decode_unicode=True):
                line_count += 1
                print(f'第{line_count}行: {repr(line)}')
                
                if line.startswith('data: '):
                    data_str = line[6:]  # 移除 'data: ' 前缀
                    if data_str.strip() == '[DONE]':
                        print('🏁 收到结束标记')
                        break
                    
                    try:
                        data = json.loads(data_str)
                        print(f'   解析的JSON: {json.dumps(data, ensure_ascii=False, indent=4)}')
                        
                        # 检查不同的内容字段
                        if 'payload' in data and 'content' in data['payload']:
                            content = data['payload']['content']
                            print(f'   提取的内容 (payload.content): {repr(content)}')
                            if content:
                                content_parts.append(content)
                        elif 'content' in data:
                            content = data['content']
                            print(f'   提取的内容 (content): {repr(content)}')
                            if content:
                                content_parts.append(content)
                        
                        # 检查错误信息
                        if 'error' in data:
                            error = data['error']
                            print(f'   ❌ 错误信息: {error}')
                            if 'message' in error:
                                try:
                                    # 尝试解码错误消息
                                    decoded_msg = error['message'].encode('latin1').decode('utf-8')
                                    print(f'   解码后错误: {decoded_msg}')
                                except:
                                    print(f'   原始错误: {error["message"]}')
                                
                    except json.JSONDecodeError as e:
                        print(f'   ❌ JSON解析失败: {e}')
                        
                if line_count > 100:  # 限制输出行数
                    print('... (输出截断)')
                    break
            
            print('=' * 50)
            final_content = ''.join(content_parts)
            print(f'最终内容: {repr(final_content)}')
            print(f'内容长度: {len(final_content)} 字符')
            
            if final_content:
                print('✅ 成功获取内容')
                # 尝试解码
                try:
                    decoded_content = final_content.encode('latin1').decode('utf-8')
                    print(f'解码后内容: {decoded_content}')
                except:
                    print('无法解码内容')
            else:
                print('❌ 内容为空')
                
        else:
            print(f'❌ 请求失败: {response.status_code}')
            print(f'错误内容: {response.text}')
            
    except Exception as e:
        print(f'❌ 请求异常: {e}')

if __name__ == "__main__":
    test_tencent_api()