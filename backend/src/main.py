"""網頁工具分享平台後端 - FastAPI 應用入口點"""
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api import auth, tools
from src.core.config import settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """應用程式生命週期管理"""
    # 啟動時執行
    print(f"🚀 {settings.APP_NAME} 啟動中...")
    yield
    # 關閉時執行
    print(f"👋 {settings.APP_NAME} 關閉中...")


app = FastAPI(
    title=settings.APP_NAME,
    description="網頁工具分享平台 API",
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# 設定 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# localhost:8000/health
@app.get("/health")
async def health_check() -> dict[str, str]:
    """健康檢查端點"""
    return {"status": "healthy", "message": "服務運行中"}


# 註冊 API 路由
app.include_router(auth.router, prefix="/api/v1", tags=["認證"])
app.include_router(tools.router, prefix="/api/v1", tags=["工具"])

