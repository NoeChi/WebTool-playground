"""資料庫連線和 Session 管理模組"""
from collections.abc import AsyncGenerator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from src.core.config import settings


class Base(DeclarativeBase):
    """SQLAlchemy 模型基底類別"""

    pass


# 同步引擎（用於 Alembic 遷移）
sync_engine = create_engine(
    settings.DATABASE_URL,
    pool_size=settings.DATABASE_POOL_SIZE,
    max_overflow=settings.DATABASE_MAX_OVERFLOW,
    pool_pre_ping=True,
    echo=settings.DEBUG,
)

# 同步 Session 工廠
SyncSessionLocal = sessionmaker(
    bind=sync_engine,
    autocommit=False,
    autoflush=False,
)


def get_sync_db() -> Session:
    """取得同步資料庫 Session（用於遷移和排程任務）"""
    db = SyncSessionLocal()
    try:
        return db
    finally:
        db.close()


def get_db() -> Session:
    """取得資料庫 Session（FastAPI 依賴注入用）"""
    db = SyncSessionLocal()
    try:
        yield db
    finally:
        db.close()


# 類型別名
DBSession = Annotated[Session, Depends(get_db)]
