"""API 路由註冊模組"""
from fastapi import APIRouter

# 主 API 路由
api_router = APIRouter()

# 在此註冊子路由
# from src.api import auth, tools, health
# api_router.include_router(auth.router, prefix="/auth", tags=["認證"])
# api_router.include_router(tools.router, prefix="/tools", tags=["工具"])
# api_router.include_router(health.router, prefix="/health", tags=["健康檢查"])
