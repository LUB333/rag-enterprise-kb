"""
API 路由入口
"""
from fastapi import APIRouter
from app.api.v1 import api_router

# 可以在这里注册不同版本的 API
router = APIRouter()
router.include_router(api_router)
