"""
配置管理模块
读取 .env 文件并管理全局配置
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置类"""
    
    # DashScope API Key（通义千问）
    DASHSCOPE_API_KEY: str = ""
    
    # ChromaDB 向量数据库路径
    CHROMA_DB_PATH: str = "./data/chroma_db"
    
    # PDF 上传目录
    UPLOAD_DIR: str = "./data/pdfs"
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    
    # CORS 配置
    CORS_ORIGINS: list = ["http://localhost:5173"]
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# 全局配置实例
settings = Settings()


def ensure_directories():
    """确保必要的目录存在"""
    dirs = [settings.CHROMA_DB_PATH, settings.UPLOAD_DIR]
    for d in dirs:
        Path(d).mkdir(parents=True, exist_ok=True)
