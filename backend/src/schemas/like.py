"""按讚事件 Pydantic schemas"""
from pydantic import BaseModel, Field


class LikeResponse(BaseModel):
    """按讚回應"""

    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="訊息")
    liked: bool = Field(..., description="當前是否已按讚")
    total_likes: int = Field(..., description="工具總按讚數")


class LikeStatusResponse(BaseModel):
    """按讚狀態回應"""

    liked: bool = Field(..., description="當前使用者是否已按讚")
    total_likes: int = Field(..., description="工具總按讚數")
