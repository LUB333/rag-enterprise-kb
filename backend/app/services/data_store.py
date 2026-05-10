"""
数据持久化服务
将知识库和文档数据保存到 JSON 文件
"""
import json
import os
from typing import Dict, Any, List
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

# 数据文件路径
DATA_DIR = os.path.join(os.path.dirname(settings.CHROMA_DB_PATH), "app_data")
KB_FILE = os.path.join(DATA_DIR, "knowledge_bases.json")
DOCS_FILE = os.path.join(DATA_DIR, "documents.json")
CONVERSATIONS_FILE = os.path.join(DATA_DIR, "conversations.json")


def ensure_data_dir():
    """确保数据目录存在"""
    os.makedirs(DATA_DIR, exist_ok=True)


def save_knowledge_bases(knowledge_bases: Dict[str, Any]):
    """保存知识库数据到文件"""
    ensure_data_dir()
    try:
        with open(KB_FILE, "w", encoding="utf-8") as f:
            json.dump(knowledge_bases, f, ensure_ascii=False, indent=2)
        logger.info(f"知识库数据已保存: {len(knowledge_bases)} 个")
    except Exception as e:
        logger.error(f"保存知识库数据失败: {e}")


def load_knowledge_bases() -> Dict[str, Any]:
    """从文件加载知识库数据"""
    if not os.path.exists(KB_FILE):
        logger.info("知识库数据文件不存在，返回空数据")
        return {}
    
    try:
        with open(KB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"知识库数据已加载: {len(data)} 个")
        return data
    except Exception as e:
        logger.error(f"加载知识库数据失败: {e}")
        return {}


def save_documents(documents: Dict[str, Any]):
    """保存文档数据到文件"""
    ensure_data_dir()
    try:
        # 不保存 chunks 内容，避免文件过大
        docs_to_save = {}
        for doc_id, doc in documents.items():
            doc_copy = doc.copy()
            doc_copy.pop("chunks", None)  # 移除 chunks
            docs_to_save[doc_id] = doc_copy
        
        with open(DOCS_FILE, "w", encoding="utf-8") as f:
            json.dump(docs_to_save, f, ensure_ascii=False, indent=2)
        logger.info(f"文档数据已保存: {len(documents)} 个")
    except Exception as e:
        logger.error(f"保存文档数据失败: {e}")


def load_documents() -> Dict[str, Any]:
    """从文件加载文档数据"""
    if not os.path.exists(DOCS_FILE):
        logger.info("文档数据文件不存在，返回空数据")
        return {}
    
    try:
        with open(DOCS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"文档数据已加载: {len(data)} 个")
        return data
    except Exception as e:
        logger.error(f"加载文档数据失败: {e}")
        return {}


# ==================== 对话历史持久化 ====================


def save_conversations(conversations: Dict[str, Any]):
    """保存对话历史到文件"""
    ensure_data_dir()
    try:
        with open(CONVERSATIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(conversations, f, ensure_ascii=False, indent=2)
        logger.info(f"对话历史已保存: {len(conversations)} 个")
    except Exception as e:
        logger.error(f"保存对话历史失败: {e}")


def load_conversations() -> Dict[str, Any]:
    """从文件加载对话历史"""
    if not os.path.exists(CONVERSATIONS_FILE):
        logger.info("对话历史文件不存在，返回空数据")
        return {}
    
    try:
        with open(CONVERSATIONS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.info(f"对话历史已加载: {len(data)} 个")
        return data
    except Exception as e:
        logger.error(f"加载对话历史失败: {e}")
        return {}
