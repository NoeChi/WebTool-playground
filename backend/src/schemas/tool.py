"""工具 Pydantic schemas"""
from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl, field_validator


class ToolCreate(BaseModel):
    """工具建立請求"""

    url: str = Field(
        ...,
        max_length=2048,
        description="工具網址（須為有效 URL）",
    )
    name: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="工具名稱（1-50 字元）",
    )
    description: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="工具描述（1-500 字元）",
    )

    @field_validator("url")
    @classmethod
    def validate_url(cls, v: str) -> str:
        v = v.strip()
        if not v.startswith(("http://", "https://")):
            raise ValueError("網址必須以 http:// 或 https:// 開頭")
        return v

    @field_validator("name", "description")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        return v.strip()


class ToolUpdate(BaseModel):
    """工具更新請求"""

    name: str | None = Field(
        None,
        min_length=1,
        max_length=50,
        description="工具名稱",
    )
    description: str | None = Field(
        None,
        min_length=1,
        max_length=500,
        description="工具描述",
    )

    @field_validator("name", "description")
    @classmethod
    def strip_whitespace(cls, v: str | None) -> str | None:
        if v is not None:
            return v.strip()
        return v


class UploaderResponse(BaseModel):
    """上傳者資訊回應"""

    id: int
    username: str

    class Config:
        from_attributes = True


class ToolResponse(BaseModel):
    """工具資訊回應"""

    id: int = Field(..., description="工具 ID")
    url: str = Field(..., description="工具網址")
    name: str = Field(..., description="工具名稱")
    description: str = Field(..., description="工具描述")
    uploader: UploaderResponse = Field(..., description="上傳者資訊")
    total_clicks: int = Field(..., description="總點擊次數")
    monthly_clicks: int = Field(..., description="當月點擊次數")
    total_likes: int = Field(0, description="總按讚數")
    user_liked: bool = Field(False, description="當前使用者是否已按讚")
    created_at: datetime = Field(..., description="上傳時間")
    updated_at: datetime = Field(..., description="最後更新時間")
    rank: int | None = Field(None, description="排名（僅在排序時提供）")

    class Config:
        from_attributes = True


class ToolListResponse(BaseModel):
    """工具列表回應"""

    items: list[ToolResponse] = Field(..., description="工具列表")
    total: int = Field(..., description="總數量")
    page: int = Field(..., description="當前頁碼")
    page_size: int = Field(..., description="每頁數量")
    pages: int = Field(..., description="總頁數")
