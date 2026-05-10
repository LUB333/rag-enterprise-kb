"""
PDF 解析服务
支持多种解析方式：
1. PyPDF2 - 基础文本提取（默认）
2. minerU - 高级 PDF 解析（待集成）
3. LangChain PDF 加载器
"""
import os
import tempfile
from pathlib import Path
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class PDFParser:
    """PDF 解析器"""
    
    def __init__(self, parser_type: str = "pypdf2"):
        self.parser_type = parser_type
        self._init_parser()
    
    def _init_parser(self):
        """初始化解析器"""
        if self.parser_type == "pypdf2":
            try:
                import PyPDF2
                self.parser = PyPDF2
                logger.info("PyPDF2 解析器初始化成功")
            except ImportError:
                logger.warning("PyPDF2 未安装，尝试安装...")
                os.system("pip install PyPDF2")
                import PyPDF2
                self.parser = PyPDF2
        
        elif self.parser_type == "mineru":
            # TODO: 集成 minerU
            logger.info("minerU 解析器待集成")
            self.parser = None
        
        elif self.parser_type == "langchain":
            try:
                from langchain_community.document_loaders import PyPDFLoader
                self.parser = PyPDFLoader
                logger.info("LangChain PDF 加载器初始化成功")
            except ImportError:
                logger.error("LangChain 未安装")
                self.parser = None
    
    def parse(self, file_path: str) -> Dict:
        """
        解析 PDF 文件
        
        Args:
            file_path: PDF 文件路径
            
        Returns:
            {
                "text": str,  # 完整文本
                "pages": List[str],  # 每页文本
                "metadata": dict,  # 元数据
                "chunks": List[str]  # 文本分块
            }
        """
        if self.parser_type == "pypdf2":
            return self._parse_with_pypdf2(file_path)
        elif self.parser_type == "langchain":
            return self._parse_with_langchain(file_path)
        else:
            raise ValueError(f"不支持的解析器类型: {self.parser_type}")
    
    def _parse_with_pypdf2(self, file_path: str) -> Dict:
        """使用 PyPDF2 解析"""
        text = ""
        pages = []
        metadata = {}
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = self.parser.PdfReader(file)
                
                # 提取元数据
                if pdf_reader.metadata:
                    metadata = {
                        "title": pdf_reader.metadata.get("/Title", ""),
                        "author": pdf_reader.metadata.get("/Author", ""),
                        "subject": pdf_reader.metadata.get("/Subject", ""),
                        "creator": pdf_reader.metadata.get("/Creator", ""),
                        "pages": len(pdf_reader.pages)
                    }
                
                # 提取每页文本
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        pages.append(page_text)
                        text += page_text + "\n\n"
                
                logger.info(f"PyPDF2 解析完成: {len(pages)} 页")
        
        except Exception as e:
            logger.error(f"PyPDF2 解析失败: {e}")
            raise
        
        return {
            "text": text.strip(),
            "pages": pages,
            "metadata": metadata,
            "chunks": []
        }
    
    def _parse_with_langchain(self, file_path: str) -> Dict:
        """使用 LangChain 解析"""
        try:
            loader = self.parser(file_path)
            documents = loader.load()
            
            text = "\n\n".join([doc.page_content for doc in documents])
            pages = [doc.page_content for doc in documents]
            metadata = documents[0].metadata if documents else {}
            
            logger.info(f"LangChain 解析完成: {len(documents)} 页")
            
            return {
                "text": text,
                "pages": pages,
                "metadata": metadata,
                "chunks": []
            }
        
        except Exception as e:
            logger.error(f"LangChain 解析失败: {e}")
            raise
    
    def parse_bytes(self, file_bytes: bytes, filename: str = "temp.pdf") -> Dict:
        """
        从字节流解析 PDF
        
        Args:
            file_bytes: PDF 文件字节
            filename: 临时文件名
            
        Returns:
            解析结果
        """
        # 保存到临时文件
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, filename)
        
        with open(temp_path, 'wb') as f:
            f.write(file_bytes)
        
        try:
            result = self.parse(temp_path)
        finally:
            # 清理临时文件
            if os.path.exists(temp_path):
                os.remove(temp_path)
        
        return result


# 全局解析器实例
pdf_parser = PDFParser(parser_type="pypdf2")
