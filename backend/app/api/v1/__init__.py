"""
API V1 路由入口
"""
from fastapi import APIRouter
from app.api.v1.endpoints import chat, knowledge_base, system, conversation

api_router = APIRouter(prefix="/api/v1")

# 注册各模块路由
api_router.include_router(chat.router)
api_router.include_router(knowledge_base.router)
api_router.include_router(system.router)
api_router.include_router(conversation.router)
