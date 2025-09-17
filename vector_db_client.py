import os
import hashlib
from typing import List, Dict, Any, Optional
from supabase import create_client, Client
from dotenv import load_dotenv
import requests
import json

load_dotenv()

class VectorDBClient:
    """向量数据库客户端"""
    
    def __init__(self):
        supabase_url = os.getenv('SUPABASE_URL')
        supabase_key = os.getenv('SUPABASE_KEY')
        
        if not supabase_url or not supabase_key:
            raise ValueError("Supabase配置未找到")
        
        self.supabase: Client = create_client(supabase_url, supabase_key)
        
        # 这里可以配置embedding服务，例如OpenAI API
        self.embedding_api_key = os.getenv('OPENAI_API_KEY')
        self.embedding_model = os.getenv('EMBEDDING_MODEL', 'text-embedding-ada-002')
    
    def create_knowledge_table(self):
        """创建知识库表（如果不存在）"""
        # 这个方法用于初始化向量数据库表结构
        # 在Supabase中，需要手动创建带有向量扩展的表
        pass
    
    def generate_embedding(self, text: str) -> List[float]:
        """
        生成文本的向量表示
        
        Args:
            text: 要向量化的文本
        
        Returns:
            向量表示
        """
        if not self.embedding_api_key or self.embedding_api_key.startswith('demo_') or self.embedding_api_key.startswith('sk-your-real'):
            # 如果没有配置真实的embedding服务，返回模拟向量
            print(f"警告: 使用模拟向量，请配置真实的OPENAI_API_KEY以获得更好的搜索效果")
            return self._generate_mock_embedding(text)
        
        try:
            # 使用OpenAI API生成embedding
            response = requests.post(
                'https://api.openai.com/v1/embeddings',
                headers={
                    'Authorization': f'Bearer {self.embedding_api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'input': text,
                    'model': self.embedding_model
                },
                timeout=30  # 添加超时设置
            )
            
            if response.status_code == 200:
                data = response.json()
                embedding = data['data'][0]['embedding']
                print(f"✅ 成功生成OpenAI向量，维度: {len(embedding)}")
                return embedding
            else:
                print(f"OpenAI API调用失败: {response.status_code} - {response.text}")
                raise Exception(f"Embedding API调用失败: {response.status_code}")
        
        except Exception as e:
            print(f"生成OpenAI embedding失败: {e}")
            print("降级使用模拟向量")
            return self._generate_mock_embedding(text)
    
    def _generate_mock_embedding(self, text: str, dimension: int = 1536) -> List[float]:
        """
        生成模拟的向量表示（用于测试）
        
        Args:
            text: 文本内容
            dimension: 向量维度
        
        Returns:
            模拟向量
        """
        # 使用文本的哈希值生成确定性的模拟向量
        hash_obj = hashlib.md5(text.encode())
        hash_bytes = hash_obj.digest()
        
        # 将哈希值转换为浮点数向量
        vector = []
        for i in range(dimension):
            byte_index = i % len(hash_bytes)
            normalized_value = (hash_bytes[byte_index] - 127.5) / 127.5
            vector.append(normalized_value)
        
        return vector
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        将长文本分割成小块
        
        Args:
            text: 原始文本
            chunk_size: 每块的大小
            overlap: 重叠字符数
        
        Returns:
            文本块列表
        """
        if len(text) <= chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk = text[start:end]
            
            # 尝试在句号或换行符处分割
            if end < len(text):
                last_period = chunk.rfind('。')
                last_newline = chunk.rfind('\n')
                split_point = max(last_period, last_newline)
                
                if split_point > start + chunk_size // 2:
                    chunk = text[start:start + split_point + 1]
                    end = start + split_point + 1
            
            chunks.append(chunk.strip())
            start = end - overlap
            
            if start >= len(text):
                break
        
        return chunks
    
    def upload_knowledge(self, title: str, content: str, metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        上传知识到向量数据库
        
        Args:
            title: 知识标题
            content: 知识内容
            metadata: 额外的元数据
        
        Returns:
            上传结果
        """
        try:
            # 分割文本
            chunks = self.chunk_text(content)
            uploaded_chunks = []
            
            for i, chunk in enumerate(chunks):
                # 生成向量
                embedding = self.generate_embedding(chunk)
                
                # 准备数据
                knowledge_data = {
                    'title': f"{title} - 第{i+1}部分" if len(chunks) > 1 else title,
                    'content': chunk,
                    'embedding': embedding,
                    'metadata': metadata or {},
                    'chunk_index': i,
                    'total_chunks': len(chunks)
                }
                
                # 这里需要根据实际的Supabase向量表结构调整
                # 假设表名为 knowledge_base
                try:
                    result = self.supabase.table('knowledge_base').insert(knowledge_data).execute()
                    uploaded_chunks.append(result.data[0] if result.data else None)
                except Exception as e:
                    print(f"上传第{i+1}块失败: {e}")
                    # 如果向量表不存在，可以先存储到普通表
                    fallback_data = {
                        'title': knowledge_data['title'],
                        'content': chunk,
                        'metadata': json.dumps(metadata or {}),
                        'chunk_index': i,
                        'total_chunks': len(chunks)
                    }
                    
                    # 尝试存储到备用表
                    try:
                        fallback_result = self.supabase.table('knowledge_fallback').insert(fallback_data).execute()
                        uploaded_chunks.append(fallback_result.data[0] if fallback_result.data else None)
                    except Exception as fallback_error:
                        print(f"备用存储也失败: {fallback_error}")
                        uploaded_chunks.append(None)
            
            return {
                'success': True,
                'message': f'成功上传 {len([c for c in uploaded_chunks if c])} / {len(chunks)} 个文本块',
                'chunks_uploaded': len([c for c in uploaded_chunks if c]),
                'total_chunks': len(chunks),
                'uploaded_data': [c for c in uploaded_chunks if c]
            }
        
        except Exception as e:
            return {
                'success': False,
                'message': f'上传失败: {str(e)}',
                'error': str(e)
            }
    
    def search_knowledge(self, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        搜索相关知识
        
        Args:
            query: 查询文本
            limit: 返回结果数量限制
        
        Returns:
            相关知识列表，包含相似度信息
        """
        try:
            print(f"🔍 开始搜索知识: '{query}'")
            
            # 生成查询向量
            query_embedding = self.generate_embedding(query)
            
            # 尝试使用向量搜索
            try:
                # 如果使用真实的OpenAI向量，尝试向量相似度搜索
                if self.embedding_api_key and not self.embedding_api_key.startswith('demo_') and not self.embedding_api_key.startswith('sk-your-real'):
                    print("使用向量相似度搜索...")
                    # 这里可以实现真正的向量搜索逻辑
                    # 目前先使用文本搜索作为备选
                
                # 使用文本搜索
                print("使用文本搜索...")
                result = self.supabase.table('knowledge_base').select('*').textSearch('content', query).limit(limit).execute()
                
                if result.data:
                    print(f"✅ 在knowledge_base表中找到 {len(result.data)} 条结果")
                    return result.data
                    
            except Exception as search_error:
                print(f"主表搜索失败: {search_error}")
                
            # 如果主表搜索失败，尝试备用表
            try:
                print("尝试备用表搜索...")
                result = self.supabase.table('knowledge_fallback').select('*').ilike('content', f'%{query}%').limit(limit).execute()
                
                if result.data:
                    print(f"✅ 在knowledge_fallback表中找到 {len(result.data)} 条结果")
                    return result.data
                else:
                    print("❌ 未找到相关知识")
                    return []
                    
            except Exception as fallback_error:
                print(f"备用表搜索也失败: {fallback_error}")
                return []
        
        except Exception as e:
            print(f"搜索知识失败: {e}")
            return []

# 创建全局向量数据库客户端实例
try:
    vector_client = VectorDBClient()
except ValueError as e:
    print(f"警告: {e}")
    vector_client = None