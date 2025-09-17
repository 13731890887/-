#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""  
校园社交测试平台 - 简单工作流
实现两个Agent的协作：意图识别 + 结果美化 (支持流式输出)
"""

import os
import json
import requests
from datetime import datetime
from supabase import create_client, Client
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 你需要安装 openai 库: pip install openai
from openai import OpenAI

class CampusWorkflow:
    def __init__(self):
        # 初始化Supabase客户端
        self.supabase_url = os.getenv('SUPABASE_URL')
        self.supabase_key = os.getenv('SUPABASE_ANON_KEY')
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        
        # 腾讯智能体配置
        self.bot_app_key1 = os.getenv('BOT_APP_KEY1')  # 意图识别Agent
        self.bot_app_key2 = os.getenv('BOT_APP_KEY2')  # 结果美化Agent
        self.api_url = os.getenv('TENCENT_AGENT_API_URL', 'https://wss.lke.cloud.tencent.com/v1/qbot/chat/sse')
        
        # 会话ID
        self.session_id = f"test_session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # 初始化OpenAI客户端
        self.openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY')) # 确保你的.env文件里有OPENAI_API_KEY
        
    def call_tencent_agent(self, bot_app_key: str, content: str) -> str:
        """
        调用腾讯智能体 SSE 流式 API，实时输出流式响应
        """
        payload = {
            "session_id": self.session_id,
            "bot_app_key": bot_app_key,
            "visitor_biz_id": f"campus_user_{int(datetime.now().timestamp())}",
            "content": content,
            "incremental": True,
            "streaming_throttle": 10,
            "visitor_labels": [],
            "custom_variables": {},
            "search_network": "disable",
            "stream": "enable",
            "workflow_status": "disable",
            "tcadp_user_id": ""
        }
        
        headers = {
            "Content-Type": "application/json",
            "Accept": "text/event-stream"
        }
        
        full_response_content = []
        # 注意：这里的 print 语句是流式输出的核心
        print("\n🔄 智能体回答中...", end="", flush=True)

        try:
            with requests.post(self.api_url, json=payload, headers=headers, timeout=30, stream=True) as response:
                response.raise_for_status()
                
                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8')
                        if decoded_line.startswith('data:'):
                            json_str = decoded_line[len('data:'):].strip()
                            if json_str == "[DONE]":
                                break
                            try:
                                data = json.loads(json_str)
                                content_chunk = ""
                                
                                if 'content' in data:
                                    content_chunk = data['content']
                                elif 'payload' in data and 'content' in data['payload']:
                                    content_chunk = data['payload']['content']
                                
                                if content_chunk:
                                    print(content_chunk, end="", flush=True)  # <--- 这就是流式输出的关键
                                    full_response_content.append(content_chunk)
                                    
                            except json.JSONDecodeError:
                                continue

            print()
            return "".join(full_response_content) if full_response_content else "API返回了空的流内容"

        except requests.exceptions.RequestException as e:
            print(f"\n❌ 网络请求失败: {str(e)}")
            return f"网络请求失败: {str(e)}"
        except Exception as e:
            print(f"\n❌ API调用失败: {str(e)}")
            return f"API调用失败: {str(e)}"
    
    def query_clubs_database(self, query_type: str, keywords: str = None) -> list:
        """
        查询社团数据库
        """
        try:
            if query_type == "all_clubs":
                result = self.supabase.rpc('search_clubs', {
                    'search_term': None,
                    'club_category': None,
                    'club_status': 'active',
                    'limit_count': 10
                }).execute()
            elif query_type == "search_clubs" and keywords:
                result = self.supabase.rpc('search_clubs', {
                    'search_term': keywords,
                    'club_category': None,
                    'club_status': 'active',
                    'limit_count': 10
                }).execute()
            else:
                result = self.supabase.rpc('search_clubs', {
                    'search_term': None,
                    'club_category': None,
                    'club_status': 'active',
                    'limit_count': 5
                }).execute()
            
            return result.data if result.data else []
        except Exception as e:
            print(f"数据库查询失败: {e}")
            return []
    
    def get_embedding(self, text: str, model="text-embedding-3-small") -> list[float]:
        """
        使用OpenAI模型将文本转换为向量。
        """
        try:
            response = self.openai_client.embeddings.create(input=[text], model=model)
            return response.data[0].embedding
        except Exception as e:
            print(f"获取Embedding失败: {e}")
            # 返回一个全零向量作为备用，避免程序崩溃
            return [0.0] * 1536
    
    def search_vector_database(self, query_text):
        """使用向量搜索在数据库中查找相关文档"""
        try:
            # 获取查询文本的向量嵌入
            query_embedding = self.get_embedding(query_text)
            
            # 打印调试信息
            print(f"生成查询向量并执行向量搜索...")
            
            # 使用Supabase客户端执行RPC调用
            try:
                # 调用Supabase RPC函数进行向量搜索
                results = self.supabase.rpc(
                    'search_similar_documents',
                    {
                        'query_embedding': query_embedding,
                        'match_threshold': 0.5,
                        'match_count': 1  # 只返回1个最相关的结果
                    }
                ).execute()
                
                # 打印调试信息
                print(f"向量搜索结果数量: {len(results.data) if results.data else 0}")
                
                if results.data and len(results.data) > 0:
                    # 处理结果
                    documents = []
                    for row in results.data:
                        doc = {
                            "id": row.get('id'),
                            "content": row.get('content'),
                            "similarity": row.get('similarity'),
                            "metadata": row.get('metadata')
                        }
                        documents.append(doc)
                    return documents
                else:
                    print("向量搜索未找到结果，尝试普通文档查询...")
                    # 备选方案：如果向量搜索没有结果，尝试普通的文本搜索
                    results = self.supabase.from_('documents').select('id, content, metadata').ilike('content', f'%{query_text}%').limit(1).execute()  # 只返回1个结果
                    
                    print(f"普通查询结果数量: {len(results.data) if results.data else 0}")
                    
                    documents = []
                    for row in results.data:
                        doc = {
                            "id": row.get('id'),
                            "content": row.get('content'),
                            "metadata": row.get('metadata'),
                            "similarity": 0.0  # 普通搜索没有相似度分数
                        }
                        documents.append(doc)
                    return documents
            except Exception as e:
                print(f"Supabase查询错误: {e}")
                return []
        except Exception as e:
            print(f"向量搜索错误: {e}")
            return []
    
    # =========================================================================
    # START: 主要修改区域
    # =========================================================================
    
    def process_user_query(self, user_input: str):
        """
        处理用户查询的完整工作流
        """
        print(f"\n=== 处理用户查询 ===")
        print(f"用户输入: {user_input}")
        
        # 步骤1: 调用第一个Agent进行意图识别
        print("\n步骤1: 意图识别...")
        intent_response = self.call_tencent_agent(self.bot_app_key1, user_input)
        print(f"\n意图识别完成")
        
        try:
            # 尝试从回复中提取JSON部分，兼容 Agent 可能返回的 markdown 格式
            json_start = intent_response.find('{')
            json_end = intent_response.rfind('}') + 1
            
            if json_start != -1 and json_end != -1:
                json_content = intent_response[json_start:json_end]
                intent_data = json.loads(json_content)
            else:
                raise json.JSONDecodeError("未在回复中找到有效的JSON对象", intent_response, 0)
                
        except json.JSONDecodeError as e:
            print(f"\n⚠️ 意图识别JSON解析失败: {e}")
            print(f"原始回复: {intent_response[:200]}...")
            # 将整个回复作为通用聊天的内容，交给Agent 2处理
            intent_data = {"type": "general", "response": intent_response}
        
        # 步骤2: 根据意图执行相应的数据查询
        print("\n步骤2: 数据查询...")
        query_result = []
        # 使用 'type' 字段，而不是 'query_type'
        query_type = intent_data.get("type", "general") 
        print(f"识别到的意图类型: {query_type}")

        if query_type == "structured":
            # 使用 'command' 字段，而不是 'executable_code'
            sql_command = intent_data.get("command", "")
            print(f"接收到的指令: {sql_command}")
            
            # 使用更健壮的方式解析和执行指令
            if sql_command and "search_clubs" in sql_command:
                try:
                    # 使用正则表达式从指令中提取 search_term 的值
                    import re
                    match = re.search(r"search_term\s*=>\s*'([^']+)'|search_term\s*=>\s*\"([^\"]+)\"", sql_command)
                    if match:
                        # 获取匹配的组，可能是第一个或第二个捕获组
                        search_term = match.group(1) if match.group(1) else match.group(2)
                        print(f"从指令中提取的搜索词: '{search_term}'")
                        
                        # 特殊处理某些关键词
                        if "足球社" in search_term:
                            search_term = "足球"
                        elif "篮球社" in search_term:
                            search_term = "篮球"
                        elif "乒乓球社" in search_term:
                            search_term = "乒乓球"
                        
                        # 直接调用数据库函数
                        query_result = self.supabase.rpc('search_clubs', {
                            'search_term': search_term,
                            'club_category': None,
                            'club_status': None, # 允许搜索所有状态的社团，更灵活
                            'limit_count': 10
                        }).execute().data
                    else:
                        print("警告: 在指令中找到了 'search_clubs' 但无法提取 'search_term'")
                        query_result = []
                except Exception as e:
                    print(f"数据库执行失败: {e}")
                    query_result = []
            else:
                # 如果指令为空或不是关于社团的，可以执行一个默认查询
                query_result = self.query_clubs_database("all_clubs")
                
        elif query_type == "vector":
            embedding_text = intent_data.get("query_embedding_text", user_input)
            print(f"执行向量搜索，关键词: '{embedding_text}'")
            query_result = self.search_vector_database(embedding_text)
        
        elif query_type == "general":
             # 对于通用聊天，直接将Agent 1的回复内容传递给Agent 2
            query_result = intent_data.get("response", "你好，有什么可以帮你的吗？")

        if isinstance(query_result, list):
            print(f"查询到 {len(query_result)} 条相关记录")
        
        # 步骤3: 调用第二个Agent进行结果美化与最终输出
        print("\n步骤3: 结果美化与最终输出...")
        
        # 构建输入给Agent 2的数据
        final_input_data = {}
        if not query_result and query_type != "general":
             final_input_data = {
                "type": "empty",
                "message": f"抱歉，关于\"{user_input}\"，我没有找到直接相关的信息。"
            }
        else:
            final_input_data = {
                "type": query_type,
                "data": query_result if query_result else intent_data.get("response", "")
            }
            
        # 将用户问题和格式化的查询结果传给Agent 2
        combined_content = f"请根据以下JSON数据，友好地回答用户的问题。\n用户问题: {user_input}\n\n数据:\n{json.dumps(final_input_data, ensure_ascii=False, indent=2)}"
        
        # 这是最关键的一步
        # 我们不再接收返回值，而是让 call_tencent_agent 函数内部的 print 语句
        # 直接把第二个Agent的回答流式地打印出来，作为最终结果。
        print("\n✅ **最终回答:**")
        self.call_tencent_agent(self.bot_app_key2, combined_content)
        # 函数执行到这里就结束了，不再有 return 语句
    
    def run_workflow(self, user_input: str):
        """
        运行智能体工作流
        """
        # 这个函数现在只是一个简单的包装
        self.process_user_query(user_input)

def main():
    """
    主函数 - 示例用法
    """
    try:
        workflow = CampusWorkflow()
        
        user_query = input("你好！我是Campus AI，请输入您的问题: ")
        
        # run_workflow 不再返回任何东西，它自己会完成所有打印
        workflow.run_workflow(user_query)
        
        # 不再需要下面的代码，因为结果已经在 run_workflow 中流式打印了
        # result = workflow.run_workflow(user_query)
        # print(f"\n最终回答: {result['formatted_response']}")
             
    except Exception as e:
        print(f"程序运行出错: {e}")

if __name__ == "__main__":
    main()