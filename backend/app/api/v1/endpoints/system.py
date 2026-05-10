"""
系统相关接口
"""
from fastapi import APIRouter
from app.models.schemas import SystemStatus, BaseResponse
from app.core.config import settings
from app.services.vector_store import vector_store
from app.services.data_store import load_knowledge_bases, load_documents

router = APIRouter(prefix="/system", tags=["系统"])


@router.get("/status", response_model=BaseResponse)
async def get_system_status():
    """
    获取系统状态
    """
    # 检查向量数据库连接状态
    vector_db_connected = False
    try:
        if vector_store.client:
            vector_db_connected = True
    except Exception:
        vector_db_connected = False
    
    # 加载知识库和文档数量
    knowledge_bases = load_knowledge_bases()
    documents = load_documents()
    
    return BaseResponse(
        code=200,
        message="获取成功",
        data={
            "status": "running",
            "version": "0.1.0",
            "api_key_configured": bool(settings.DASHSCOPE_API_KEY),
            "vector_db_connected": vector_db_connected,
            "knowledge_base_count": len(knowledge_bases),
            "document_count": len(documents)
        }
    )


@router.get("/config", response_model=BaseResponse)
async def get_config():
    """
    获取系统配置（脱敏）
    """
    return BaseResponse(
        code=200,
        message="获取成功",
        data={
            "host": settings.HOST,
            "port": settings.PORT,
            "debug": settings.DEBUG,
            "chroma_db_path": settings.CHROMA_DB_PATH,
            "upload_dir": settings.UPLOAD_DIR
        }
    )
