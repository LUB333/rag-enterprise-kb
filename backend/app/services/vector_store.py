"""
向量数据库服务
基于 ChromaDB 实现文档存储和检索
"""
import os
import uuid
from typing import List, Dict, Optional
import chromadb
from chromadb.config import Settings
from langchain_core.documents import Document
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class VectorStore:
    """向量数据库服务"""
    
    def __init__(self):
        self.client = None
        self._init_client()
    
    def _init_client(self):
        """初始化 ChromaDB 客户端"""
        try:
            # 使用持久化存储
            self.client = chromadb.PersistentClient(
                path=settings.CHROMA_DB_PATH,
                settings=Settings(
                    anonymized_telemetry=False
                )
            )
            logger.info(f"ChromaDB 客户端初始化成功: {settings.CHROMA_DB_PATH}")
        except Exception as e:
            logger.error(f"ChromaDB 客户端初始化失败: {e}")
            raise
    
    def get_or_create_collection(self, kb_id: str):
        """
        获取或创建知识库集合
        
        Args:
            kb_id: 知识库 ID
            
        Returns:
            ChromaDB Collection
        """
        collection_name = f"kb_{kb_id}"
        
        try:
            collection = self.client.get_or_create_collection(
                name=collection_name,
                metadata={"kb_id": kb_id}
            )
            return collection
        except Exception as e:
            logger.error(f"创建集合失败: {e}")
            raise
    
    def add_documents(
        self, 
        kb_id: str, 
        documents: List[Document],
        embeddings: List[List[float]]
    ) -> List[str]:
        """
        添加文档到向量数据库
        
        Args:
            kb_id: 知识库 ID
            documents: Document 列表
            embeddings: 嵌入向量列表
            
        Returns:
            文档 ID 列表
        """
        collection = self.get_or_create_collection(kb_id)
        
        ids = []
        texts = []
        metadatas = []
        
        for i, doc in enumerate(documents):
            doc_id = str(uuid.uuid4())
            ids.append(doc_id)
            texts.append(doc.page_content)
            
            # 处理元数据（确保值是字符串或数字）
            metadata = {}
            for key, value in doc.metadata.items():
                if isinstance(value, (str, int, float, bool)):
                    metadata[key] = value
                else:
                    metadata[key] = str(value)
            
            metadatas.append(metadata)
        
        try:
            collection.add(
                ids=ids,
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas
            )
            
            logger.info(f"添加 {len(documents)} 个文档到知识库 {kb_id}")
            return ids
        
        except Exception as e:
            logger.error(f"添加文档失败: {e}")
            raise
    
    def search(
        self, 
        kb_id: str, 
        query_embedding: List[float],
        top_k: int = 5
    ) -> List[Dict]:
        """
        向量检索
        
        Args:
            kb_id: 知识库 ID
            query_embedding: 查询向量
            top_k: 返回结果数量
            
        Returns:
            检索结果列表
        """
        collection = self.get_or_create_collection(kb_id)
        
        try:
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=top_k,
                include=["documents", "metadatas", "distances"]
            )
            
            # 格式化结果
            formatted_results = []
            for i in range(len(results["ids"][0])):
                formatted_results.append({
                    "id": results["ids"][0][i],
                    "content": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i]
                })
            
            logger.info(f"检索完成: 找到 {len(formatted_results)} 个相关文档")
            return formatted_results
        
        except Exception as e:
            logger.error(f"向量检索失败: {e}")
            raise
    
    def delete_document(self, kb_id: str, doc_id: str):
        """
        删除文档
        
        Args:
            kb_id: 知识库 ID
            doc_id: 文档 ID
        """
        collection = self.get_or_create_collection(kb_id)
        
        try:
            collection.delete(ids=[doc_id])
            logger.info(f"删除文档: {doc_id}")
        except Exception as e:
            logger.error(f"删除文档失败: {e}")
            raise
    
    def get_collection_stats(self, kb_id: str) -> Dict:
        """
        获取集合统计信息
        
        Args:
            kb_id: 知识库 ID
            
        Returns:
            统计信息
        """
        collection = self.get_or_create_collection(kb_id)
        
        try:
            count = collection.count()
            return {
                "kb_id": kb_id,
                "document_count": count
            }
        except Exception as e:
            logger.error(f"获取统计信息失败: {e}")
            raise
    
    def delete_collection(self, kb_id: str):
        """
        删除知识库集合
        
        Args:
            kb_id: 知识库 ID
        """
        collection_name = f"kb_{kb_id}"
        
        try:
            self.client.delete_collection(name=collection_name)
            logger.info(f"删除集合: {collection_name}")
        except Exception as e:
            logger.error(f"删除集合失败: {e}")
            raise


# 全局向量数据库实例
vector_store = VectorStore()
