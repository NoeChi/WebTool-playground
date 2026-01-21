"""身份驗證 API 端點"""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from src.core.database import get_db
from src.schemas.auth import AuthResponse, RefreshTokenRequest, UserCreate, UserLogin
from src.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["認證"])


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """取得身份驗證服務實例"""
    return AuthService(db)


@router.post(
    "/register",
    # API 回傳的資料格式必須符合 AuthResponse 模型。FastAPI 會自動過濾掉不在模型中的多餘欄位。
    response_model=AuthResponse,
    # 執行成功時，回傳 HTTP 狀態碼 201（代表已成功建立資源），而非預設的 200。
    status_code=status.HTTP_201_CREATED,
    # 執行成功時，回傳 HTTP 狀態碼 201（代表已成功建立資源），而非預設的 200。
    summary="使用者註冊",
    description="註冊新帳戶，成功後自動登入並返回認證令牌",
)
async def register(
    user_data: UserCreate,
    auth_service: AuthService = Depends(get_auth_service),
) -> AuthResponse:
    """
    使用者註冊

    - **username**: 帳號（3-50 字元，僅允許英數字和底線）
    - **password**: 密碼（至少 8 字元，須包含大小寫字母和數字）
    """
    return auth_service.register(user_data)


@router.post(
    "/login",
    response_model=AuthResponse,
    summary="使用者登入",
    description="使用帳號密碼登入，返回認證令牌",
)
async def login(
    credentials: UserLogin,
    auth_service: AuthService = Depends(get_auth_service),
) -> AuthResponse:
    """
    使用者登入

    - **username**: 帳號
    - **password**: 密碼
    """
    return auth_service.login(credentials.username, credentials.password)


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="使用者登出",
    description="登出當前會話（客戶端需清除本地令牌）",
)
async def logout() -> None:
    """
    使用者登出

    注意：此 API 主要用於清除伺服器端會話（如有實作）。
    客戶端應自行清除本地儲存的令牌。
    """
    # 目前使用無狀態 JWT，登出邏輯由客戶端處理
    # 如需實作令牌黑名單，可在此加入邏輯
    return None


@router.post(
    "/refresh",
    response_model=AuthResponse,
    summary="重整令牌",
    description="使用重整令牌取得新的存取令牌",
)
async def refresh_token(
    request: RefreshTokenRequest,
    auth_service: AuthService = Depends(get_auth_service),
) -> AuthResponse:
    """
    重整存取令牌

    - **refresh_token**: 重整令牌
    """
    return auth_service.refresh_token(request.refresh_token)
