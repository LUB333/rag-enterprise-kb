"""
RAG 检索服务
整合向量检索和 LLM 生成
"""
from typing import List, Dict, Optional
from langchain_core.documents import Document
import logging

from app.services.vector_store import vector_store
from app.services.embedding import embedding_service

logger = logging.getLogger(__name__)


class RAGService:
    """RAG 服务"""
    
    def __init__(self):
        self.vector_store = vector_store
        self.embedding = embedding_service
    
    def add_documents_to_kb(
        self, 
        kb_id: str, 
        documents: List[Document]
    ) -> List[str]:
        """
        将文档添加到知识库
        
        Args:
            kb_id: 知识库 ID
            documents: Document 列表
            
        Returns:
            文档 ID 列表
        """
        if not documents:
            return []
        
        try:
            # 生成嵌入向量
            texts = [doc.page_content for doc in documents]
            embeddings = self.embedding.embed_documents(texts)
            
            # 存储到向量数据库
            doc_ids = self.vector_store.add_documents(kb_id, documents, embeddings)
            
            logger.info(f"添加 {len(documents)} 个文档到知识库 {kb_id}")
            return doc_ids
        
        except Exception as e:
            logger.error(f"添加文档到知识库失败: {e}")
            raise
    
    def retrieve(
        self, 
        query: str, 
        kb_id: str,
        top_k: int = 5
    ) -> List[Dict]:
        """
        检索相关文档
        
        Args:
            query: 查询文本
            kb_id: 知识库 ID
            top_k: 返回结果数量
            
        Returns:
            检索结果列表
        """
        try:
            # 生成查询向量
            query_embedding = self.embedding.embed_query(query)
            
            # 向量检索
            results = self.vector_store.search(kb_id, query_embedding, top_k)
            
            logger.info(f"检索完成: '{query}' -> {len(results)} 个结果")
            return results
        
        except Exception as e:
            logger.error(f"检索失败: {e}")
            raise
    
    def build_context(self, results: List[Dict]) -> str:
        """
        构建上下文
        
        Args:
            results: 检索结果
            
        Returns:
            上下文文本
        """
        if not results:
            return ""
        
        contexts = []
        for i, result in enumerate(results):
            content = result["content"]
            metadata = result.get("metadata", {})
            source = metadata.get("source", "未知")
            page = metadata.get("page", "")
            
            context = f"[文档 {i+1}] 来源: {source}"
            if page:
                context += f" (第{page}页)"
            context += f"\n{content}\n"
            
            contexts.append(context)
        
        return "\n".join(contexts)
    
    def get_kb_stats(self, kb_id: str) -> Dict:
        """
        获取知识库统计信息
        
        Args:
            kb_id: 知识库 ID
            
        Returns:
            统计信息
        """
        return self.vector_store.get_collection_stats(kb_id)


# 全局 RAG 服务实例
rag_service = RAGService()
