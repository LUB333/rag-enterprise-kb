"""
嵌入服务
基于 DashScope 实现文本嵌入
"""
from typing import List, Dict
import dashscope
from dashscope import TextEmbedding
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """嵌入服务"""
    
    def __init__(self):
        self.api_key = settings.DASHSCOPE_API_KEY
        self.model = "text-embedding-v2"  # DashScope 嵌入模型
        
        if self.api_key:
            dashscope.api_key = self.api_key
            logger.info("DashScope 嵌入服务初始化成功")
        else:
            logger.warning("DashScope API Key 未配置")
    
    def embed_text(self, text: str) -> List[float]:
        """
        嵌入单个文本
        
        Args:
            text: 输入文本
            
        Returns:
            嵌入向量
        """
        if not self.api_key:
            raise ValueError("DashScope API Key 未配置")
        
        try:
            response = TextEmbedding.call(
                model=self.model,
                input=text
            )
            
            if response.status_code == 200:
                embedding = response.output["embeddings"][0]["embedding"]
                return embedding
            else:
                raise Exception(f"嵌入失败: {response.message}")
        
        except Exception as e:
            logger.error(f"文本嵌入失败: {e}")
            raise
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        批量嵌入文本
        
        Args:
            texts: 文本列表
            
        Returns:
            嵌入向量列表
        """
        if not self.api_key:
            raise ValueError("DashScope API Key 未配置")
        
        try:
            # DashScope 支持批量嵌入
            response = TextEmbedding.call(
                model=self.model,
                input=texts
            )
            
            if response.status_code == 200:
                embeddings = [
                    item["embedding"] 
                    for item in response.output["embeddings"]
                ]
                return embeddings
            else:
                raise Exception(f"批量嵌入失败: {response.message}")
        
        except Exception as e:
            logger.error(f"批量嵌入失败: {e}")
            raise
    
    def embed_query(self, query: str) -> List[float]:
        """
        嵌入查询文本
        
        Args:
            query: 查询文本
            
        Returns:
            嵌入向量
        """
        return self.embed_text(query)
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        嵌入文档文本（批量）
        
        Args:
            texts: 文档文本列表
            
        Returns:
            嵌入向量列表
        """
        return self.embed_texts(texts)


# 全局嵌入服务实例
embedding_service = EmbeddingService()
