from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
from dotenv import load_dotenv
from supabase import create_client, Client
import requests
import json
from datetime import datetime
import uuid
from tencent_ai_client import ai_client
from vector_db_client import vector_client

# 加载环境变量
load_dotenv()

app = Flask(__name__)
CORS(app)

# Supabase配置
supabase_url = os.getenv('SUPABASE_URL')
supabase_key = os.getenv('SUPABASE_KEY')

# 检查Supabase配置是否有效
supabase = None
if supabase_url and supabase_key and not supabase_url.startswith('https://demo'):
    try:
        supabase: Client = create_client(supabase_url, supabase_key)
        print("✅ Supabase数据库连接已初始化")
    except Exception as e:
        print(f"❌ Supabase数据库连接失败: {e}")
        supabase = None
else:
    print("⚠️ 使用演示配置，数据库功能已禁用。请在.env文件中配置真实的Supabase URL和密钥")

# 腾讯智能体配置
TENCENT_BOT_APP_KEY_QUERY = os.getenv('TENCENT_BOT_APP_KEY_QUERY')
TENCENT_BOT_APP_KEY_ANALYSIS = os.getenv('TENCENT_BOT_APP_KEY_ANALYSIS')
TENCENT_API_URL = os.getenv('TENCENT_API_URL', 'https://api.tencent.com/bot')

@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')

@app.route('/api/caller/<phone_number>', methods=['GET'])
def get_caller_info(phone_number):
    """根据电话号码获取患者信息"""
    try:
        import sqlite3
        
        # 连接SQLite数据库
        conn = sqlite3.connect('health_consultation.db')
        cursor = conn.cursor()
        
        # 查询患者信息
        cursor.execute("SELECT * FROM callers WHERE phone = ?", (phone_number,))
        caller_row = cursor.fetchone()
        
        if not caller_row:
            conn.close()
            return jsonify({'error': '未找到该电话号码的患者信息'}), 404
        
        # 获取列名
        cursor.execute("PRAGMA table_info(callers)")
        columns = [column[1] for column in cursor.fetchall()]
        
        # 构建患者信息字典
        caller_info = dict(zip(columns, caller_row))
        
        # 查询通话记录
        cursor.execute("SELECT * FROM call_records WHERE caller_phone = ? ORDER BY call_date DESC", (phone_number,))
        records_rows = cursor.fetchall()
        
        # 获取通话记录列名
        cursor.execute("PRAGMA table_info(call_records)")
        record_columns = [column[1] for column in cursor.fetchall()]
        
        # 构建通话记录列表
        call_records = []
        for row in records_rows:
            record = dict(zip(record_columns, row))
            call_records.append(record)
        
        conn.close()
        
        return jsonify({
            'caller': caller_info,
            'call_records': call_records
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/call-records/<caller_id>', methods=['GET'])
def get_call_records(caller_id):
    """获取患者的通话记录"""
    try:
        records_response = supabase.table('call_records').select('*').eq('caller_id', caller_id).order('call_date', desc=True).execute()
        
        return jsonify({
            'records': records_response.data
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/caller', methods=['POST'])
def create_or_update_caller():
    """创建或更新来电者信息"""
    try:
        data = request.get_json()
        phone_number = data.get('phone_number')
        name = data.get('name', '')
        
        if not phone_number:
            return jsonify({'error': '电话号码不能为空'}), 400
        
        # 检查是否已存在
        existing_caller = supabase.table('callers').select('*').eq('phone_number', phone_number).execute()
        
        if existing_caller.data:
            # 更新现有记录
            caller_id = existing_caller.data[0]['id']
            update_data = {'name': name} if name else {}
            if update_data:
                supabase.table('callers').update(update_data).eq('id', caller_id).execute()
            return jsonify({'message': '来电者信息已更新', 'caller_id': caller_id})
        else:
            # 创建新记录
            new_caller = supabase.table('callers').insert({
                'phone_number': phone_number,
                'name': name
            }).execute()
            return jsonify({'message': '新来电者记录已创建', 'caller_id': new_caller.data[0]['id']})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/query-ai-with-knowledge', methods=['POST'])
def query_ai_with_knowledge():
    """使用向量库知识增强的AI查询接口"""
    try:
        if not ai_client:
            return jsonify({'error': '智能体客户端未初始化', 'success': False}), 500
            
        data = request.get_json()
        question = data.get('question', '')
        knowledge_results = data.get('knowledge_results', [])
        search_success = data.get('search_success', False)
        
        if not question:
            return jsonify({'error': '问题内容不能为空', 'success': False}), 400
        
        print(f"🤖 AI查询开始 - 问题: {question}")
        print(f"📚 知识库结果数量: {len(knowledge_results)}")
        
        # 构建增强的查询内容
        if knowledge_results and len(knowledge_results) > 0:
            # 提取知识内容
            knowledge_context = "\n\n".join([
                f"知识片段{i+1}: {result.get('title', '无标题')}\n内容: {result.get('content', '')[:500]}"
                for i, result in enumerate(knowledge_results[:3])  # 最多使用3个最相关的结果
            ])
            
            enhanced_query = f"""请基于以下知识库信息回答用户问题：

用户问题：{question}

相关知识库信息：
{knowledge_context}

请结合上述知识库信息，为用户提供准确、专业的回答。如果知识库信息不足以完全回答问题，请基于你的专业知识补充回答，并说明哪些部分来自知识库，哪些是基于通用知识的建议。"""
        else:
            enhanced_query = f"""用户问题：{question}

注意：当前没有找到相关的知识库信息，请基于你的专业知识为用户提供帮助和建议。"""
        
        print(f"📝 发送给AI的增强查询长度: {len(enhanced_query)} 字符")
        
        # 调用腾讯智能体API
        response = ai_client.query_knowledge_base(enhanced_query)
        
        # 提取回答内容
        if isinstance(response, dict):
            answer = response.get('content', response.get('response', response.get('answer', '抱歉，暂时无法获取回答')))
        else:
            answer = str(response) if response else '抱歉，暂时无法获取回答'
        
        print(f"✅ AI回答获取成功，长度: {len(answer)} 字符")
        
        return jsonify({
            'success': True,
            'response': answer,
            'knowledge_used': len(knowledge_results) > 0,
            'knowledge_count': len(knowledge_results),
            'sources': knowledge_results[:3] if knowledge_results else []
        })
    
    except Exception as e:
        print(f"❌ AI查询失败: {e}")
        return jsonify({
            'error': f'AI查询失败: {str(e)}',
            'success': False
        }), 500

@app.route('/api/query-ai', methods=['POST'])
def query_ai():
    """原有的AI查询接口（保持兼容性）"""
    try:
        if not ai_client:
            return jsonify({'error': '智能体客户端未初始化'}), 500
            
        data = request.get_json()
        question = data.get('question', '')
        
        if not question:
            return jsonify({'error': '问题内容不能为空'}), 400
        
        # 先查询向量库获取相关知识
        knowledge_context = ""
        sources = []
        
        if vector_client:
            try:
                search_results = vector_client.search_knowledge(question, limit=3)
                if search_results:
                    knowledge_context = "\n".join([result.get('content', '') for result in search_results])
                    sources = search_results
            except Exception as e:
                print(f"向量库查询失败: {e}")
        
        # 构建查询内容，包含向量库信息
        query_content = f"用户问题: {question}\n\n相关知识库信息:\n{knowledge_context}" if knowledge_context else question
        
        # 调用腾讯智能体API
        response = ai_client.query_knowledge_base(query_content)
        
        # 提取回答内容
        answer = response.get('content', response.get('response', '抱歉，暂时无法获取回答'))
        
        return jsonify({
            'answer': answer,
            'sources': sources,
            'raw_response': response
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/process-conversation-structured', methods=['POST'])
def process_conversation_structured():
    """使用智能体2处理对话记录并返回结构化数据"""
    try:
        if not ai_client:
            return jsonify({'error': '智能体客户端未初始化'}), 500
            
        data = request.get_json()
        conversation_text = data.get('conversation_text', '')
        caller_phone = data.get('caller_phone', '')
        
        if not conversation_text:
            return jsonify({'error': '对话内容不能为空'}), 400
        
        # 调用智能体2进行结构化数据处理
        ai_response = ai_client.process_structured_data(conversation_text)
        
        # 解析AI返回的结构化数据
        structured_data = {}
        
        if isinstance(ai_response, dict):
            # 尝试从content字段解析JSON
            content = ai_response.get('content', '')
            if content:
                try:
                    import json
                    # 尝试解析JSON内容
                    if content.strip().startswith('{') and content.strip().endswith('}'):
                        structured_data = json.loads(content)
                    else:
                        # 如果不是纯JSON，尝试提取JSON部分
                        import re
                        json_match = re.search(r'\{.*\}', content, re.DOTALL)
                        if json_match:
                            structured_data = json.loads(json_match.group())
                        else:
                            # 如果无法解析JSON，创建基本结构
                            structured_data = {
                                'caller_phone': caller_phone,
                                'conversation_summary': content,
                                'raw_response': content
                            }
                except json.JSONDecodeError:
                    # JSON解析失败，返回基本信息
                    structured_data = {
                        'caller_phone': caller_phone,
                        'conversation_summary': content,
                        'raw_response': content,
                        'parse_error': 'JSON解析失败'
                    }
            else:
                structured_data = {
                    'caller_phone': caller_phone,
                    'error': '智能体未返回有效内容',
                    'raw_response': ai_response
                }
        
        # 确保基本字段存在
        if 'caller_phone' not in structured_data and caller_phone:
            structured_data['caller_phone'] = caller_phone
        
        if 'call_date' not in structured_data:
            from datetime import datetime
            structured_data['call_date'] = datetime.now().strftime('%Y-%m-%d')
        
        # 保存结构化数据到数据库（可选）
        try:
            from datetime import datetime
            
            # 首先查找或创建来电者记录
            caller_id = None
            if supabase and caller_phone:
                # 查找现有来电者
                caller_response = supabase.table('callers').select('id').eq('phone_number', caller_phone).execute()
                
                if caller_response.data:
                    caller_id = caller_response.data[0]['id']
                else:
                    # 创建新的来电者记录
                    new_caller = {
                        'phone_number': caller_phone,
                        'name': structured_data.get('caller_name', '')
                    }
                    caller_insert = supabase.table('callers').insert(new_caller).execute()
                    if caller_insert.data:
                        caller_id = caller_insert.data[0]['id']
            
            # 创建通话记录
            if caller_id and supabase:
                call_record = {
                    'caller_id': caller_id,
                    'call_date': datetime.now().isoformat(),
                    'symptoms_summary': structured_data.get('symptoms', ''),
                    'advice_summary': structured_data.get('advice', ''),
                    'full_record_text': conversation_text
                }
                
                insert_result = supabase.table('call_records').insert(call_record).execute()
                print(f"✅ 对话记录已保存到call_records表，ID: {insert_result.data[0]['id'] if insert_result.data else 'unknown'}")
            else:
                print("⚠️ 数据库连接未配置或来电者信息缺失，跳过数据存储")
            
        except Exception as db_error:
            print(f"❌ 数据库存储失败: {db_error}")
            # 不影响主要功能，继续返回结果
        
        return jsonify({
            'success': True,
            'structured_data': structured_data,
            'original_conversation': conversation_text,
            'processing_timestamp': datetime.now().isoformat()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e),
            'conversation_text': conversation_text if 'conversation_text' in locals() else ''
        }), 500

@app.route('/api/analyze-conversation', methods=['POST'])
def analyze_conversation():
    """分析对话并提取数据"""
    try:
        if not ai_client:
            return jsonify({'error': '智能体客户端未初始化'}), 500
            
        data = request.get_json()
        conversation_text = data.get('conversation_text', '')
        
        if not conversation_text:
            return jsonify({'error': '对话内容不能为空'}), 400
        
        # 调用分析智能体
        ai_response = ai_client.analyze_conversation(conversation_text)
        
        # 提取结构化数据
        extracted_data = ai_client.extract_analysis_data(ai_response)
        
        # 验证必要字段
        phone_number = extracted_data.get('phone', '')
        if not phone_number or len(phone_number) != 11:
            return jsonify({'error': '未能提取到有效的11位手机号码'}), 400
        
        # 获取或创建来电者记录
        caller_response = supabase.table('callers').select('id').eq('phone_number', phone_number).execute()
        
        if not caller_response.data:
            # 创建新的来电者记录
            from datetime import datetime as dt
            new_caller = {
                'phone_number': phone_number,
                'name': extracted_data.get('name', ''),
                'last_symptoms': extracted_data.get('symptoms', ''),
                'last_advice': extracted_data.get('suggestion', ''),
                'created_at': dt.now().isoformat(),
                'updated_at': dt.now().isoformat()
            }
            caller_insert_result = supabase.table('callers').insert(new_caller).execute()
            caller_id = caller_insert_result.data[0]['id']
        else:
            caller_id = caller_response.data[0]['id']
        
        # 保存通话记录
        from datetime import datetime as dt
        call_record = {
            'caller_id': caller_id,
            'call_date': extracted_data.get('call_date', dt.now().strftime('%Y-%m-%d')),
            'symptoms_summary': extracted_data.get('symptoms', ''),
            'advice_summary': extracted_data.get('suggestion', ''),
            'full_record_text': conversation_text
        }
        
        # 插入通话记录到数据库
        insert_result = supabase.table('call_records').insert(call_record).execute()
        
        # 更新来电者信息（使用最新的症状和建议）
        if extracted_data.get('symptoms') or extracted_data.get('suggestion'):
            from datetime import datetime as dt
            update_data = {}
            if extracted_data.get('name'):
                update_data['name'] = extracted_data.get('name')
            if extracted_data.get('symptoms'):
                update_data['last_symptoms'] = extracted_data.get('symptoms')
            if extracted_data.get('suggestion'):
                update_data['last_advice'] = extracted_data.get('suggestion')
            
            if update_data:
                update_data['updated_at'] = dt.now().isoformat()
                supabase.table('callers').update(update_data).eq('id', caller_id).execute()
        
        return jsonify({
            'message': '对话分析完成，记录已保存',
            'analysis': ai_response,
            'extracted_data': extracted_data,
            'record_id': insert_result.data[0]['id'] if insert_result.data else None,
            'caller_id': caller_id
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-conversation', methods=['POST'])
def save_conversation():
    """保存对话记录"""
    try:
        data = request.get_json()
        caller_id = data.get('caller_id')
        conversation_text = data.get('conversation_text', '')
        symptoms_summary = data.get('symptoms_summary', '')
        advice_summary = data.get('advice_summary', '')
        
        if not caller_id or not conversation_text:
            return jsonify({'error': '患者ID和对话内容不能为空'}), 400
        
        # 保存通话记录
        call_record = {
            'caller_id': caller_id,
            'call_date': datetime.now().isoformat(),
            'symptoms_summary': symptoms_summary,
            'advice_summary': advice_summary,
            'full_record_text': conversation_text
        }
        
        result = supabase.table('call_records').insert(call_record).execute()
        
        return jsonify({
            'success': True,
            'message': '对话记录已保存',
            'record_id': result.data[0]['id']
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/experience-docs', methods=['GET'])
def get_experience_docs():
    """获取经验文档列表"""
    try:
        if not vector_client:
            return jsonify({'error': '向量数据库客户端未初始化'}), 500
        
        # 获取所有经验文档
        docs = vector_client.get_all_documents()
        
        return jsonify({
            'success': True,
            'documents': docs
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/experience-docs', methods=['POST'])
def upload_experience_doc():
    """上传经验文档"""
    try:
        if not vector_client:
            return jsonify({'error': '向量数据库客户端未初始化'}), 500
        
        data = request.get_json()
        title = data.get('title', '').strip()
        content = data.get('content', '').strip()
        category = data.get('category', 'experience')
        
        if not title or not content:
            return jsonify({'error': '标题和内容不能为空'}), 400
        
        # 准备元数据
        metadata = {
            'upload_time': datetime.now().isoformat(),
            'source': 'experience_upload',
            'category': category,
            'type': 'experience_document'
        }
        
        # 上传到向量数据库
        result = vector_client.upload_knowledge(title, content, metadata)
        
        return jsonify({
            'success': True,
            'message': '经验文档上传成功'
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/upload-knowledge', methods=['POST'])
def upload_knowledge():
    """上传知识到向量数据库"""
    try:
        if not vector_client:
            return jsonify({'error': '向量数据库客户端未初始化'}), 500
        
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        title = data.get('title', '').strip()
        content = data.get('content', '').strip()
        
        if not title or not content:
            return jsonify({'error': '标题和内容不能为空'}), 400
        
        # 准备元数据
        metadata = {
            'upload_time': datetime.now().isoformat(),
            'source': data.get('source', 'manual_upload'),
            'category': data.get('category', 'general'),
            'tags': data.get('tags', [])
        }
        
        # 上传到向量数据库
        result = vector_client.upload_knowledge(title, content, metadata)
        
        if result['success']:
            return jsonify({
                'success': True,
                'message': result['message'],
                'chunks_uploaded': result['chunks_uploaded'],
                'total_chunks': result['total_chunks']
            })
        else:
            return jsonify({
                'success': False,
                'error': result['message']
            }), 500
    
    except Exception as e:
        return jsonify({'error': f'上传知识失败: {str(e)}'}), 500

@app.route('/api/search-knowledge', methods=['POST'])
def search_knowledge():
    """搜索知识库"""
    try:
        if not vector_client:
            return jsonify({'error': '向量数据库客户端未初始化'}), 500
        
        data = request.get_json()
        if not data:
            return jsonify({'error': '请求数据为空'}), 400
        
        query = data.get('query', '').strip()
        limit = data.get('limit', 5)
        
        if not query:
            return jsonify({'error': '查询内容不能为空'}), 400
        
        # 搜索知识库
        results = vector_client.search_knowledge(query, limit)
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results)
        })
    
    except Exception as e:
        return jsonify({'error': f'搜索知识失败: {str(e)}'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/api/call-record/<record_id>')
def get_call_record_detail(record_id):
    """获取单个通话记录的详细信息"""
    try:
        # 查询通话记录详情
        response = supabase.table('call_records').select('*').eq('id', record_id).execute()
        
        if not response.data:
            return jsonify({'error': '通话记录不存在'}), 404
        
        record = response.data[0]
        
        # 获取患者信息
        caller_response = supabase.table('callers').select('phone_number').eq('id', record['caller_id']).execute()
        caller_phone = caller_response.data[0]['phone_number'] if caller_response.data else None
        
        # 添加患者手机号到记录中
        record['caller_phone'] = caller_phone
        
        return jsonify({'record': record})
        
    except Exception as e:
        print(f"获取通话记录详情失败: {e}")
        return jsonify({'error': '获取通话记录详情失败'}), 500

@app.route('/api/experience-docs/<doc_id>')
def get_experience_doc(doc_id):
    """获取单个经验文档详情"""
    try:
        response = supabase.table('experience_docs').select('*').eq('id', doc_id).execute()
        
        if not response.data:
            return jsonify({'error': '文档不存在'}), 404
        
        return jsonify({'document': response.data[0]})
        
    except Exception as e:
        print(f"获取经验文档失败: {e}")
        return jsonify({'error': '获取文档失败'}), 500

@app.route('/api/experience-docs/<doc_id>', methods=['PUT'])
def update_experience_doc(doc_id):
    """更新经验文档"""
    try:
        data = request.get_json()
        title = data.get('title', '').strip()
        content = data.get('content', '').strip()
        
        if not title or not content:
            return jsonify({'error': '标题和内容不能为空'}), 400
        
        # 更新文档
        response = supabase.table('experience_docs').update({
            'title': title,
            'content': content,
            'updated_at': datetime.now().isoformat()
        }).eq('id', doc_id).execute()
        
        if not response.data:
            return jsonify({'error': '文档不存在'}), 404
        
        return jsonify({'message': '文档更新成功', 'document': response.data[0]})
        
    except Exception as e:
        print(f"更新经验文档失败: {e}")
        return jsonify({'error': '更新文档失败'}), 500

@app.route('/api/experience-docs/<doc_id>', methods=['DELETE'])
def delete_experience_doc(doc_id):
    """删除经验文档"""
    try:
        # 检查文档是否存在
        check_response = supabase.table('experience_docs').select('id').eq('id', doc_id).execute()
        
        if not check_response.data:
            return jsonify({'error': '文档不存在'}), 404
        
        # 删除文档
        response = supabase.table('experience_docs').delete().eq('id', doc_id).execute()
        
        return jsonify({'message': '文档删除成功'})
        
    except Exception as e:
        print(f"删除经验文档失败: {e}")
        return jsonify({'error': '删除文档失败'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)