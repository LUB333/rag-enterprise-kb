"""
知识库管理相关接口
"""
import os
import uuid
import shutil
import hashlib
from datetime import datetime
from fastapi import APIRouter, UploadFile, File, HTTPException
from app.models.schemas import (
    KnowledgeBaseCreate, 
    KnowledgeBaseResponse, 
    DocumentResponse,
    BaseResponse
)
from app.core.config import settings
from app.services.pdf_parser import pdf_parser
from app.services.document_processor import document_processor
from app.services.rag_service import rag_service
from app.services.data_store import (
    save_knowledge_bases, 
    load_knowledge_bases,
    save_documents,
    load_documents
)

router = APIRouter(prefix="/kb", tags=["知识库"])

# 加载持久化数据
knowledge_bases = load_knowledge_bases()
documents = load_documents()


@router.post("/", response_model=BaseResponse)
async def create_knowledge_base(kb: KnowledgeBaseCreate):
    """
    创建新知识库
    """
    kb_id = str(uuid.uuid4())
    now = datetime.now().isoformat()
    
    knowledge_bases[kb_id] = {
        "id": kb_id,
        "name": kb.name,
        "description": kb.description,
        "document_count": 0,
        "created_at": now,
        "updated_at": now
    }
    
    # 保存到文件
    save_knowledge_bases(knowledge_bases)
    
    return BaseResponse(
        code=200,
        message="知识库创建成功",
        data=knowledge_bases[kb_id]
    )


@router.get("/", response_model=BaseResponse)
async def list_knowledge_bases():
    """
    获取知识库列表
    """
    return BaseResponse(
        code=200,
        message="获取成功",
        data={"knowledge_bases": list(knowledge_bases.values())}
    )


@router.get("/{kb_id}", response_model=BaseResponse)
async def get_knowledge_base(kb_id: str):
    """
    获取知识库详情
    """
    if kb_id not in knowledge_bases:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    return BaseResponse(
        code=200,
        message="获取成功",
        data=knowledge_bases[kb_id]
    )


def calculate_file_hash(file_content: bytes) -> str:
    """计算文件 MD5 哈希值"""
    return hashlib.md5(file_content).hexdigest()


@router.post("/{kb_id}/upload", response_model=BaseResponse)
async def upload_document(kb_id: str, file: UploadFile = File(...)):
    """
    上传文档到知识库
    
    支持 PDF 文件上传，自动解析并分块
    相同文件不会重复上传
    """
    # 检查知识库是否存在
    if kb_id not in knowledge_bases:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 检查文件类型
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="仅支持 PDF 文件")
    
    # 读取文件内容
    file_content = await file.read()
    
    # 计算文件哈希
    file_hash = calculate_file_hash(file_content)
    
    # 检查是否已存在相同文件（同一知识库内）
    for existing_doc_id, existing_doc in documents.items():
        if (existing_doc["kb_id"] == kb_id and 
            existing_doc.get("file_hash") == file_hash):
            return BaseResponse(
                code=200,
                message="文件已存在，无需重复上传",
                data={
                    "doc_id": existing_doc_id,
                    "filename": existing_doc["filename"],
                    "chunk_count": existing_doc["chunk_count"],
                    "duplicate": True
                }
            )
    
    # 生成文档 ID
    doc_id = str(uuid.uuid4())
    
    # 保存文件
    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, f"{doc_id}.pdf")
    
    try:
        # 保存上传的文件
        with open(file_path, "wb") as buffer:
            buffer.write(file_content)
        
        # 解析 PDF
        parse_result = pdf_parser.parse(file_path)
        
        # 文本分块
        chunks = document_processor.process_pdf_result(
            parse_result, 
            file.filename
        )
        
        # 添加到向量数据库
        chunk_ids = rag_service.add_documents_to_kb(kb_id, chunks)
        
        # 保存文档信息
        documents[doc_id] = {
            "id": doc_id,
            "kb_id": kb_id,
            "filename": file.filename,
            "status": "completed",
            "chunk_count": len(chunks),
            "chunk_ids": chunk_ids,
            "file_path": file_path,
            "file_hash": file_hash,
            "chunks": chunks
        }
        
        # 更新知识库文档数量
        knowledge_bases[kb_id]["document_count"] += 1
        knowledge_bases[kb_id]["updated_at"] = datetime.now().isoformat()
        
        # 保存到文件
        save_knowledge_bases(knowledge_bases)
        save_documents(documents)
        
        return BaseResponse(
            code=200,
            message="文档上传并解析成功",
            data={
                "doc_id": doc_id,
                "filename": file.filename,
                "chunk_count": len(chunks),
                "pages": len(parse_result.get("pages", []))
            }
        )
    
    except Exception as e:
        # 清理文件
        if os.path.exists(file_path):
            os.remove(file_path)
        
        raise HTTPException(status_code=500, detail=f"文档处理失败: {str(e)}")


@router.get("/{kb_id}/documents", response_model=BaseResponse)
async def list_documents(kb_id: str):
    """
    获取知识库的文档列表
    """
    if kb_id not in knowledge_bases:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    kb_documents = [
        doc for doc in documents.values() 
        if doc["kb_id"] == kb_id
    ]
    
    return BaseResponse(
        code=200,
        message="获取成功",
        data={"documents": kb_documents}
    )


@router.delete("/{kb_id}/documents/{doc_id}", response_model=BaseResponse)
async def delete_document(kb_id: str, doc_id: str):
    """
    删除文档
    """
    if kb_id not in knowledge_bases:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    if doc_id not in documents:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    doc = documents[doc_id]
    
    # 删除文件
    if os.path.exists(doc["file_path"]):
        os.remove(doc["file_path"])
    
    # 从向量数据库删除
    try:
        from app.services.vector_store import vector_store
        vector_store.delete_document(kb_id, doc_id)
    except Exception as e:
        print(f"删除向量数据失败: {e}")
    
    # 更新知识库文档数量
    knowledge_bases[kb_id]["document_count"] -= 1
    knowledge_bases[kb_id]["updated_at"] = datetime.now().isoformat()
    
    # 删除文档记录
    del documents[doc_id]
    
    # 保存到文件
    save_knowledge_bases(knowledge_bases)
    save_documents(documents)
    
    return BaseResponse(
        code=200,
        message="删除成功",
        data={"doc_id": doc_id}
    )


@router.get("/{kb_id}/stats", response_model=BaseResponse)
async def get_knowledge_base_stats(kb_id: str):
    """
    获取知识库统计信息
    """
    if kb_id not in knowledge_bases:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    try:
        from app.services.vector_store import vector_store
        stats = vector_store.get_collection_stats(kb_id)
    except Exception as e:
        stats = {"document_count": 0}
    
    return BaseResponse(
        code=200,
        message="获取成功",
        data={
            "kb_id": kb_id,
            "kb_name": knowledge_bases[kb_id]["name"],
            "document_count": knowledge_bases[kb_id]["document_count"],
            "vector_count": stats.get("document_count", 0)
        }
    )
