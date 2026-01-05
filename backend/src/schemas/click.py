"""點擊事件 Pydantic schemas"""
from datetime import datetime

from pydantic import BaseModel, Field


class ClickResponse(BaseModel):
    """點擊回應"""

    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="訊息")
    total_clicks: int = Field(..., description="更新後的總點擊數")
    monthly_clicks: int = Field(..., description="更新後的月點擊數")
