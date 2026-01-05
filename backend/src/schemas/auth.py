"""身份驗證 Pydantic schemas"""
from pydantic import BaseModel, Field, field_validator
import re


class UserCreate(BaseModel):
    """使用者註冊請求"""

    username: str = Field(
        ...,
        min_length=3,
        max_length=50,
        description="使用者帳號（3-50 字元，僅允許英數字和底線）",
    )
    password: str = Field(
        ...,
        min_length=8,
        description="密碼（至少 8 字元，須包含大小寫字母和數字）",
    )

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("帳號僅允許英文字母、數字和底線")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("密碼須包含至少一個大寫字母")
        if not any(c.islower() for c in v):
            raise ValueError("密碼須包含至少一個小寫字母")
        if not any(c.isdigit() for c in v):
            raise ValueError("密碼須包含至少一個數字")
        return v


class UserLogin(BaseModel):
    """使用者登入請求"""

    username: str = Field(..., description="使用者帳號")
    password: str = Field(..., description="密碼")


class RefreshTokenRequest(BaseModel):
    """Token 重整請求"""

    refresh_token: str = Field(..., description="重整令牌")


class AuthResponse(BaseModel):
    """認證成功回應"""

    access_token: str = Field(..., description="存取令牌")
    refresh_token: str = Field(..., description="重整令牌")
    token_type: str = Field(default="bearer", description="令牌類型")
    user: "UserResponse" = Field(..., description="使用者資訊")


class UserResponse(BaseModel):
    """使用者資訊回應"""

    id: int = Field(..., description="使用者 ID")
    username: str = Field(..., description="使用者帳號")

    class Config:
        from_attributes = True


# 更新 AuthResponse 以解決前向引用
AuthResponse.model_rebuild()
