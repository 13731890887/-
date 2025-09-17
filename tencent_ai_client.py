import requests
import json
import time
from datetime import datetime
from typing import Dict, Any, Optional
import os
from dotenv import load_dotenv

load_dotenv()

class TencentAIClient:
    """腾讯智能体API客户端"""
    
    def __init__(self):
        self.api_url = os.getenv('TENCENT_API_URL', 'https://wss.lke.cloud.tencent.com/v1/qbot/chat/sse')
        self.query_bot_key = os.getenv('TENCENT_BOT_APP_KEY_QUERY')
        self.analysis_bot_key = os.getenv('TENCENT_BOT_APP_KEY_ANALYSIS')
        self.structured_bot_key = os.getenv('TENCENT_BOT_APP_KEY_STRUCTURED')
        
        if not self.query_bot_key or not self.analysis_bot_key:
            raise ValueError("腾讯智能体API密钥未配置")
        
        if not self.structured_bot_key:
            print("⚠️ 警告: 智能体2 (结构化处理) API密钥未配置，将使用分析智能体作为备用")
    
    def _make_request(self, payload):
        """发送请求到腾讯智能体API"""
        try:
            headers = {
                'Content-Type': 'application/json',
                'Accept': 'text/event-stream'
            }
            
            response = requests.post(
                self.api_url,
                json=payload,
                headers=headers,
                stream=True,
                timeout=30
            )
            
            response.raise_for_status()
            
            # 检查响应类型
            content_type = response.headers.get('content-type', '')
            if 'text/event-stream' in content_type:
                # 处理SSE响应
                return self._parse_sse_response(response)
            else:
                # 处理普通JSON响应
                return response.json()
                
        except requests.exceptions.RequestException as e:
            print(f"API请求失败: {e}")
            return {'error': f'API请求失败: {str(e)}'}
        except Exception as e:
            print(f"处理响应时出错: {e}")
            return {'error': f'处理响应时出错: {str(e)}'}
    
    def _parse_sse_response(self, response):
        """解析SSE响应"""
        try:
            content = ""
            for line in response.iter_lines(decode_unicode=False):  # 不自动解码
                if isinstance(line, bytes):
                    try:
                        line = line.decode('utf-8')
                    except UnicodeDecodeError:
                        try:
                            line = line.decode('latin1')
                        except:
                            continue
                
                if line.startswith('data: '):
                    data_str = line[6:]  # 移除 'data: ' 前缀
                    if data_str.strip() == '[DONE]':
                        break
                    try:
                        data = json.loads(data_str)
                        # 腾讯智能体API的响应格式
                        if 'payload' in data and 'content' in data['payload']:
                            raw_content = data['payload']['content']
                            # 尝试修复编码问题
                            try:
                                if isinstance(raw_content, str):
                                    # 如果内容包含转义字符，尝试解码
                                    if '\\x' in raw_content:
                                        # 将转义字符转换为实际字节，然后解码
                                        decoded_content = raw_content.encode('latin1').decode('utf-8')
                                        content += decoded_content
                                    else:
                                        content += raw_content
                                else:
                                    content += str(raw_content)
                            except:
                                content += str(raw_content)
                        elif 'content' in data:
                            raw_content = data['content']
                            try:
                                if isinstance(raw_content, str) and '\\x' in raw_content:
                                    decoded_content = raw_content.encode('latin1').decode('utf-8')
                                    content += decoded_content
                                else:
                                    content += str(raw_content)
                            except:
                                content += str(raw_content)
                        elif 'choices' in data and data['choices']:
                            delta = data['choices'][0].get('delta', {})
                            if 'content' in delta:
                                raw_content = delta['content']
                                try:
                                    if isinstance(raw_content, str) and '\\x' in raw_content:
                                        decoded_content = raw_content.encode('latin1').decode('utf-8')
                                        content += decoded_content
                                    else:
                                        content += str(raw_content)
                                except:
                                    content += str(raw_content)
                    except json.JSONDecodeError:
                        continue
            
            return {'content': content.strip()} if content else {'content': ''}
            
        except Exception as e:
            print(f"解析SSE响应失败: {e}")
            return {'error': f'解析SSE响应失败: {str(e)}'}
    
    def query_knowledge_base(self, content, session_id=None):
        """查询知识库智能体"""
        if not self.query_bot_key:
            return {'error': '查询智能体密钥未配置'}
        
        if not session_id:
            session_id = f"session_{int(time.time())}"
        
        payload = {
            "bot_app_key": self.query_bot_key,
            "session_id": session_id,
            "visitor_biz_id": f"campus_user_{int(time.time())}",
            "content": content,
            "streaming_throttle": 2,
            "incremental": True
        }
        
        return self._make_request(payload)
    
    def process_structured_data(self, conversation_text: str, session_id: Optional[str] = None) -> Dict[Any, Any]:
        """
        使用智能体2处理结构化数据
        
        Args:
            conversation_text: 对话文本
            session_id: 会话ID（可选）
        
        Returns:
            结构化处理结果
        """
        # 使用智能体2的密钥，如果没有则使用分析智能体作为备用
        bot_key = self.structured_bot_key or self.analysis_bot_key
        
        if not bot_key:
            return {'error': '结构化处理智能体密钥未配置'}
        
        if not session_id:
            session_id = f"structured_session_{int(time.time())}"
        
        # 直接将用户输入的对话文本传递给智能体2
        # 智能体2已经配置好了处理逻辑，无需额外的提示词
        payload = {
            "bot_app_key": bot_key,
            "session_id": session_id,
            "visitor_biz_id": f"structured_user_{int(time.time())}",
            "content": conversation_text,
            "streaming_throttle": 2,
            "incremental": True
        }
        
        return self._make_request(payload)
    
    def analyze_conversation(self, conversation_text: str, session_id: Optional[str] = None) -> Dict[Any, Any]:
        """
        分析对话智能体
        
        Args:
            conversation_text: 对话文本
            session_id: 会话ID（可选）
        
        Returns:
            分析结果
        """
        if not self.analysis_bot_key:
            return {'error': '分析智能体密钥未配置'}
        
        if not session_id:
            session_id = f"session_{int(time.time())}"
        
        payload = {
            "bot_app_key": self.analysis_bot_key,
            "session_id": session_id,
            "visitor_biz_id": f"campus_user_{int(time.time())}",
            "content": conversation_text,
            "streaming_throttle": 2,
            "incremental": True
        }
        
        return self._make_request(payload)
    
    def extract_analysis_data(self, ai_response: Dict[Any, Any]) -> Dict[str, str]:
        """
        从AI响应中提取结构化数据
        
        Args:
            ai_response: AI响应数据
        
        Returns:
            提取的结构化数据，包含phone、name、call_date、symptoms、suggestion字段
        """
        from datetime import datetime
        
        # 初始化返回数据结构
        extracted_data = {
            'phone': '',
            'name': '',
            'call_date': datetime.now().strftime('%Y-%m-%d'),
            'symptoms': '',
            'suggestion': ''
        }
        
        # 处理智能体返回的JSON数据
        if isinstance(ai_response, dict):
            # 直接从响应中提取标准字段
            extracted_data['phone'] = ai_response.get('phone', '')
            extracted_data['name'] = ai_response.get('name', '')
            extracted_data['symptoms'] = ai_response.get('symptoms', '')
            extracted_data['suggestion'] = ai_response.get('suggestion', '')
            
            # 处理通话日期格式
            call_date = ai_response.get('call_date', '')
            if call_date:
                try:
                    # 尝试解析日期并转换为YYYY-MM-DD格式
                    if len(call_date) == 10 and '-' in call_date:
                        # 已经是YYYY-MM-DD格式
                        extracted_data['call_date'] = call_date
                    else:
                        # 尝试其他日期格式解析
                        parsed_date = datetime.strptime(call_date, '%Y-%m-%d %H:%M:%S')
                        extracted_data['call_date'] = parsed_date.strftime('%Y-%m-%d')
                except:
                    # 如果解析失败，使用当前日期
                    extracted_data['call_date'] = datetime.now().strftime('%Y-%m-%d')
            
            # 如果响应中有嵌套的data字段
            if 'data' in ai_response and isinstance(ai_response['data'], dict):
                data = ai_response['data']
                extracted_data['phone'] = data.get('phone', extracted_data['phone'])
                extracted_data['name'] = data.get('name', extracted_data['name'])
                extracted_data['symptoms'] = data.get('symptoms', extracted_data['symptoms'])
                extracted_data['suggestion'] = data.get('suggestion', extracted_data['suggestion'])
                
                call_date = data.get('call_date', '')
                if call_date:
                    try:
                        if len(call_date) == 10 and '-' in call_date:
                            extracted_data['call_date'] = call_date
                        else:
                            parsed_date = datetime.strptime(call_date, '%Y-%m-%d %H:%M:%S')
                            extracted_data['call_date'] = parsed_date.strftime('%Y-%m-%d')
                    except:
                        pass
        
        return extracted_data
# 创建全局客户端实例
try:
    ai_client = TencentAIClient()
except ValueError as e:
    print(f"警告: {e}")
    ai_client = None