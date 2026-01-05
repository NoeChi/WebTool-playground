"""API 依賴注入模組"""
from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.core.exceptions import InvalidTokenException, UnauthorizedException
from src.core.security import decode_token
from src.models.user import User
from src.services.auth_service import AuthService


def get_token_from_header(authorization: str | None = Header(None)) -> str:
    """從 Authorization header 取得 Token"""
    if not authorization:
        raise UnauthorizedException("缺少認證標頭")

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise InvalidTokenException("認證標頭格式錯誤，應為 'Bearer <token>'")

    return token


def get_current_user(
    token: Annotated[str, Depends(get_token_from_header)],
    db: Session = Depends(get_db),
) -> User:
    """
    取得當前登入使用者

    從 JWT Token 中解析使用者 ID，查詢並返回使用者物件。

    Raises:
        InvalidTokenException: Token 無效或過期
        UnauthorizedException: 使用者不存在
    """
    payload = decode_token(token)
    if not payload:
        raise InvalidTokenException()

    # 檢查 Token 類型
    if payload.get("type") != "access":
        raise InvalidTokenException("請使用存取令牌而非重整令牌")

    user_id = payload.get("sub")
    if not user_id:
        raise InvalidTokenException("令牌缺少使用者資訊")

    auth_service = AuthService(db)
    user = auth_service.get_user_by_id(int(user_id))

    if not user:
        raise UnauthorizedException("使用者不存在")

    return user


def get_current_user_optional(
    authorization: str | None = Header(None),
    db: Session = Depends(get_db),
) -> User | None:
    """
    取得當前登入使用者（可選）

    如果沒有提供 Token 或 Token 無效，返回 None 而非拋出例外。
    用於允許訪客存取但登入使用者有額外功能的端點。
    """
    if not authorization:
        return None

    try:
        token = get_token_from_header(authorization)
        return get_current_user(token, db)
    except (InvalidTokenException, UnauthorizedException):
        return None


# 類型別名，用於 FastAPI 依賴注入
CurrentUser = Annotated[User, Depends(get_current_user)]
OptionalUser = Annotated[User | None, Depends(get_current_user_optional)]
