"""設定管理模組 - 環境變數和應用程式設定"""
from functools import lru_cache
from typing import Annotated

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """應用程式設定，從環境變數載入"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )

    # 應用程式設定
    APP_NAME: str = "網頁工具分享平台"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # API 設定
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_PREFIX: str = "/api/v1"

    # 資料庫設定
    DATABASE_URL: str = "mysql+pymysql://root:password@localhost:3306/web_tools"
    DATABASE_POOL_SIZE: int = 10
    DATABASE_MAX_OVERFLOW: int = 20

    # JWT 認證設定
    JWT_SECRET_KEY: str = "your-super-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    JWT_REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS 設定
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # 時區設定
    TIMEZONE: str = "Asia/Taipei"

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v: str | list[str]) -> list[str]:
        """解析 CORS origins，支援逗號分隔的字串格式"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v


@lru_cache
def get_settings() -> Settings:
    """取得快取的設定實例"""
    return Settings()


# 全域設定實例
settings = get_settings()
