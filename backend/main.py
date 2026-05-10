"""
RAG 企业知识库 - FastAPI 后端入口
第二阶段：基础骨架搭建完成
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings, ensure_directories
from app.core.exceptions import (
    APIException,
    api_exception_handler,
    validation_exception_handler,
    general_exception_handler
)
from app.api import router
from fastapi.exceptions import RequestValidationError


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    应用生命周期管理
    """
    # 启动时执行
    print("[START] 正在启动 RAG 企业知识库服务...")
    ensure_directories()
    print(f"[OK] 服务配置完成，监听端口: {settings.PORT}")
    yield
    # 关闭时执行
    print("[STOP] 服务正在关闭...")


# 创建 FastAPI 应用实例
app = FastAPI(
    title="RAG 企业知识库 API",
    description="基于 FastAPI 的 RAG 知识库服务",
    version="0.2.0",
    lifespan=lifespan
)

# 注册异常处理器
app.add_exception_handler(APIException, api_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, general_exception_handler)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(router)


@app.get("/")
async def root():
    """根路径 - 服务状态"""
    return {
        "message": "RAG 知识库后端服务已启动！",
        "version": "0.2.0",
        "status": "ok",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
