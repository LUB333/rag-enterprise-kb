"""
文档处理服务
使用 LangChain 进行文本分块和处理
"""
from typing import List, Dict, Optional
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import logging

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """文档处理器"""
    
    def __init__(
        self,
        chunk_size: int = 500,
        chunk_overlap: int = 50,
        separators: Optional[List[str]] = None
    ):
        """
        初始化文档处理器
        
        Args:
            chunk_size: 每个分块的大小（字符数）
            chunk_overlap: 分块之间的重叠字符数
            separators: 分隔符列表，默认按段落、句子分割
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # 默认分隔符：段落 > 句子 > 单词
        if separators is None:
            separators = ["\n\n", "\n", "。", "！", "？", "；", " ", ""]
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            separators=separators,
            length_function=len,
            is_separator_regex=False
        )
        
        logger.info(f"文档处理器初始化完成: chunk_size={chunk_size}, overlap={chunk_overlap}")
    
    def split_text(self, text: str, metadata: Optional[Dict] = None) -> List[Document]:
        """
        将文本分割成块
        
        Args:
            text: 要分割的文本
            metadata: 元数据（如文件名、页码等）
            
        Returns:
            Document 列表
        """
        if metadata is None:
            metadata = {}
        
        try:
            documents = self.text_splitter.create_documents(
                texts=[text],
                metadatas=[metadata]
            )
            
            logger.info(f"文本分块完成: {len(documents)} 块")
            return documents
        
        except Exception as e:
            logger.error(f"文本分块失败: {e}")
            raise
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        分割 Document 列表
        
        Args:
            documents: Document 列表
            
        Returns:
            分割后的 Document 列表
        """
        try:
            split_docs = self.text_splitter.split_documents(documents)
            logger.info(f"文档分块完成: {len(split_docs)} 块")
            return split_docs
        
        except Exception as e:
            logger.error(f"文档分块失败: {e}")
            raise
    
    def process_pdf_result(self, pdf_result: Dict, filename: str) -> List[Document]:
        """
        处理 PDF 解析结果
        
        Args:
            pdf_result: PDF 解析结果（来自 PDFParser）
            filename: 文件名
            
        Returns:
            Document 列表
        """
        documents = []
        
        # 按页分块
        for page_num, page_text in enumerate(pdf_result.get("pages", [])):
            if not page_text.strip():
                continue
            
            metadata = {
                "source": filename,
                "page": page_num + 1,
                **pdf_result.get("metadata", {})
            }
            
            page_docs = self.split_text(page_text, metadata)
            documents.extend(page_docs)
        
        logger.info(f"PDF 处理完成: {filename} -> {len(documents)} 块")
        return documents
    
    def get_chunk_info(self, documents: List[Document]) -> Dict:
        """
        获取分块信息统计
        
        Args:
            documents: Document 列表
            
        Returns:
            统计信息
        """
        if not documents:
            return {"count": 0, "avg_length": 0, "max_length": 0, "min_length": 0}
        
        lengths = [len(doc.page_content) for doc in documents]
        
        return {
            "count": len(documents),
            "avg_length": sum(lengths) // len(lengths),
            "max_length": max(lengths),
            "min_length": min(lengths),
            "total_length": sum(lengths)
        }


# 全局处理器实例
document_processor = DocumentProcessor(
    chunk_size=500,
    chunk_overlap=50
)
