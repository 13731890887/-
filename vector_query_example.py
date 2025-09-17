#!/usr/bin/env python3
"""
向量库查询示例代码
演示如何使用向量数据库进行知识检索
"""

import os
import sys
import json
from dotenv import load_dotenv

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from vector_db_client import VectorDBClient

# 加载环境变量
load_dotenv()

def main():
    """主函数 - 演示向量库的各种使用方法"""
    
    print("=== 向量库查询示例 ===\n")
    
    # 1. 初始化向量数据库客户端
    try:
        vector_client = VectorDBClient()
        print("✅ 向量数据库客户端初始化成功")
    except Exception as e:
        print(f"❌ 向量数据库客户端初始化失败: {e}")
        return
    
    # 2. 示例：上传医疗知识
    print("\n--- 上传医疗知识示例 ---")
    
    sample_knowledge = {
        "title": "高血压的症状和治疗",
        "content": """
        高血压是一种常见的心血管疾病，主要症状包括：
        1. 头痛、头晕
        2. 心悸、胸闷
        3. 视力模糊
        4. 耳鸣
        
        治疗方法：
        1. 药物治疗：ACE抑制剂、利尿剂等
        2. 生活方式调整：低盐饮食、适量运动
        3. 定期监测血压
        4. 戒烟限酒
        
        预防措施：
        - 保持健康体重
        - 规律作息
        - 减少压力
        - 定期体检
        """,
        "metadata": {
            "category": "心血管疾病",
            "tags": ["高血压", "心血管", "治疗", "预防"],
            "difficulty": "基础",
            "source": "医学教材"
        }
    }
    
    try:
        result = vector_client.upload_knowledge(
            title=sample_knowledge["title"],
            content=sample_knowledge["content"],
            metadata=sample_knowledge["metadata"]
        )
        
        if result["success"]:
            print(f"✅ 知识上传成功: {result['message']}")
            print(f"   - 总块数: {result['total_chunks']}")
            print(f"   - 成功上传: {result['chunks_uploaded']}")
        else:
            print(f"❌ 知识上传失败: {result['message']}")
            
    except Exception as e:
        print(f"❌ 上传过程中出错: {e}")
    
    # 3. 示例：搜索相关知识
    print("\n--- 知识搜索示例 ---")
    
    search_queries = [
        "高血压有什么症状？",
        "如何治疗心血管疾病？",
        "血压高怎么办？",
        "预防高血压的方法",
        "头痛头晕是什么原因？"
    ]
    
    for query in search_queries:
        print(f"\n🔍 搜索问题: {query}")
        
        try:
            results = vector_client.search_knowledge(query, limit=3)
            
            if results:
                print(f"   找到 {len(results)} 条相关知识:")
                for i, result in enumerate(results, 1):
                    title = result.get('title', '未知标题')
                    content_preview = result.get('content', '')[:100] + "..." if len(result.get('content', '')) > 100 else result.get('content', '')
                    
                    print(f"   {i}. 标题: {title}")
                    print(f"      内容预览: {content_preview}")
                    
                    # 如果有相似度信息
                    if 'similarity' in result:
                        print(f"      相似度: {result['similarity']:.3f}")
                    
                    print()
            else:
                print("   ❌ 未找到相关知识")
                
        except Exception as e:
            print(f"   ❌ 搜索出错: {e}")
    
    # 4. 示例：批量上传多个知识条目
    print("\n--- 批量上传示例 ---")
    
    batch_knowledge = [
        {
            "title": "糖尿病的基本知识",
            "content": "糖尿病是一组以高血糖为特征的代谢性疾病。分为1型和2型糖尿病。主要症状包括多饮、多尿、多食、体重下降。治疗包括饮食控制、运动疗法、药物治疗等。",
            "metadata": {"category": "内分泌疾病", "tags": ["糖尿病", "代谢", "血糖"]}
        },
        {
            "title": "感冒的症状和处理",
            "content": "普通感冒是由病毒感染引起的上呼吸道疾病。症状包括鼻塞、流涕、咳嗽、咽痛、轻微发热。一般7-10天自愈。处理方法包括多休息、多饮水、对症治疗。",
            "metadata": {"category": "呼吸系统疾病", "tags": ["感冒", "病毒", "上呼吸道"]}
        },
        {
            "title": "胃炎的预防和治疗",
            "content": "胃炎是胃黏膜的炎症性疾病。常见原因包括幽门螺杆菌感染、药物刺激、饮食不当等。症状有上腹痛、恶心、呕吐、食欲不振。治疗包括抗酸药、保护胃黏膜药物等。",
            "metadata": {"category": "消化系统疾病", "tags": ["胃炎", "消化", "胃黏膜"]}
        }
    ]
    
    successful_uploads = 0
    for i, knowledge in enumerate(batch_knowledge, 1):
        print(f"上传第 {i} 条知识: {knowledge['title']}")
        
        try:
            result = vector_client.upload_knowledge(
                title=knowledge["title"],
                content=knowledge["content"],
                metadata=knowledge["metadata"]
            )
            
            if result["success"]:
                successful_uploads += 1
                print(f"   ✅ 成功")
            else:
                print(f"   ❌ 失败: {result['message']}")
                
        except Exception as e:
            print(f"   ❌ 出错: {e}")
    
    print(f"\n批量上传完成: {successful_uploads}/{len(batch_knowledge)} 条成功")
    
    # 5. 示例：测试不同类型的查询
    print("\n--- 多样化查询测试 ---")
    
    test_queries = [
        ("症状查询", "头痛恶心是什么病？"),
        ("治疗方法", "糖尿病怎么治疗？"),
        ("预防措施", "如何预防胃病？"),
        ("疾病分类", "呼吸系统疾病有哪些？"),
        ("药物相关", "什么药物可以降血压？")
    ]
    
    for query_type, query in test_queries:
        print(f"\n📋 {query_type}: {query}")
        
        try:
            results = vector_client.search_knowledge(query, limit=2)
            
            if results:
                print(f"   找到 {len(results)} 条相关结果")
                for result in results:
                    title = result.get('title', '未知')
                    category = result.get('metadata', {}).get('category', '未分类')
                    print(f"   - {title} ({category})")
            else:
                print("   未找到相关结果")
                
        except Exception as e:
            print(f"   查询出错: {e}")

def test_embedding_generation():
    """测试向量生成功能"""
    print("\n=== 向量生成测试 ===")
    
    try:
        vector_client = VectorDBClient()
        
        test_texts = [
            "高血压的症状",
            "糖尿病治疗方法",
            "感冒预防措施"
        ]
        
        for text in test_texts:
            embedding = vector_client.generate_embedding(text)
            print(f"文本: {text}")
            print(f"向量维度: {len(embedding)}")
            print(f"向量前5个值: {embedding[:5]}")
            print()
            
    except Exception as e:
        print(f"向量生成测试失败: {e}")

def test_text_chunking():
    """测试文本分块功能"""
    print("\n=== 文本分块测试 ===")
    
    try:
        vector_client = VectorDBClient()
        
        long_text = """
        高血压是最常见的慢性病，也是心脑血管病最主要的危险因素。正常人的血压随内外环境变化在一定范围内波动。
        在整体人群，血压水平随年龄逐渐升高，以收缩压更为明显，但50岁后舒张压呈现下降趋势，脉压也随之加大。
        近年来，人们对心血管病危险因素的认识不断深入，高血压的诊断标准也在不断调整，目前认为同一血压水平的患者发生心血管病的危险不同。
        因此有了血压分层的概念，即发生心血管病危险度不同的患者，适宜血压水平应该不同。
        医生面对患者时在参考标准的基础上，根据其具体情况判断该患者最合适的血压范围，采用针对性的治疗措施。
        """
        
        chunks = vector_client.chunk_text(long_text, chunk_size=200, overlap=30)
        
        print(f"原文长度: {len(long_text)} 字符")
        print(f"分块数量: {len(chunks)}")
        
        for i, chunk in enumerate(chunks, 1):
            print(f"\n第 {i} 块 ({len(chunk)} 字符):")
            print(f"'{chunk.strip()}'")
            
    except Exception as e:
        print(f"文本分块测试失败: {e}")

if __name__ == "__main__":
    # 运行主要示例
    main()
    
    # 运行额外测试
    test_embedding_generation()
    test_text_chunking()
    
    print("\n=== 示例运行完成 ===")
    print("\n💡 提示:")
    print("1. 确保已正确配置 .env 文件中的 Supabase 连接信息")
    print("2. 如需使用 OpenAI Embedding，请配置 OPENAI_API_KEY")
    print("3. 确保 Supabase 项目已启用 vector 扩展")
    print("4. 可以通过 Web 界面 (http://127.0.0.1:5000) 进行交互式操作")