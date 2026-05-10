"""
Pydantic 数据模型定义
用于请求参数校验和响应数据序列化
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Literal
from datetime import datetime


# ========== 基础响应模型 ==========

class BaseResponse(BaseModel):
    """统一响应格式"""
    code: int = Field(default=200, description="状态码")
    message: str = Field(default="success", description="提示信息")
    data: Optional[dict] = Field(default=None, description="响应数据")


class ErrorResponse(BaseModel):
    """错误响应格式"""
    code: int = Field(default=500, description="错误码")
    message: str = Field(default="服务器内部错误", description="错误信息")
    detail: Optional[str] = Field(default=None, description="详细错误信息")


# ========== 知识库相关模型 ==========

class KnowledgeBaseCreate(BaseModel):
    """创建知识库请求"""
    name: str = Field(..., min_length=1, max_length=100, description="知识库名称")
    description: Optional[str] = Field(default=None, max_length=500, description="知识库描述")


class KnowledgeBaseResponse(BaseModel):
    """知识库响应"""
    id: str = Field(..., description="知识库ID")
    name: str = Field(..., description="知识库名称")
    description: Optional[str] = Field(default=None, description="知识库描述")
    document_count: int = Field(default=0, description="文档数量")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")


# ========== 文档相关模型 ==========

class DocumentUpload(BaseModel):
    """文档上传请求"""
    kb_id: str = Field(..., description="所属知识库ID")
    filename: str = Field(..., description="文件名")


class DocumentResponse(BaseModel):
    """文档响应"""
    id: str = Field(..., description="文档ID")
    kb_id: str = Field(..., description="所属知识库ID")
    filename: str = Field(..., description="文件名")
    status: Literal["processing", "completed", "failed"] = Field(..., description="处理状态")
    chunk_count: int = Field(default=0, description="分块数量")
    created_at: datetime = Field(..., description="创建时间")


# ========== 问答相关模型 ==========

class ChatRequest(BaseModel):
    """聊天请求"""
    question: str = Field(..., min_length=1, max_length=2000, description="用户问题")
    kb_id: Optional[str] = Field(default=None, description="指定知识库ID")
    history: Optional[List[dict]] = Field(default=[], description="历史对话记录")
    intent: Optional[Literal["qa", "swot", "summary", "compare"]] = Field(
        default="qa", 
        description="意图类型：qa-普通问答, swot-SWOT分析, summary-总结, compare-对比"
    )
    use_rag: Optional[bool] = Field(
        default=True, 
        description="是否使用RAG检索，false则使用通用知识回答"
    )


class ChatResponse(BaseModel):
    """聊天响应"""
    answer: str = Field(..., description="AI回答")
    sources: Optional[List[dict]] = Field(default=[], description="引用来源")
    intent: str = Field(..., description="识别的意图")
    confidence: float = Field(default=0.0, description="置信度")


class ChatMessage(BaseModel):
    """单条聊天消息"""
    role: Literal["user", "assistant"] = Field(..., description="角色")
    content: str = Field(..., description="内容")
    timestamp: datetime = Field(default_factory=datetime.now, description="时间戳")


# ========== 系统状态模型 ==========

class SystemStatus(BaseModel):
    """系统状态"""
    status: str = Field(..., description="状态")
    version: str = Field(default="0.1.0", description="版本号")
    api_key_configured: bool = Field(..., description="API Key是否已配置")
    vector_db_connected: bool = Field(default=False, description="向量数据库是否连接")
    uptime: Optional[str] = Field(default=None, description="运行时间")
