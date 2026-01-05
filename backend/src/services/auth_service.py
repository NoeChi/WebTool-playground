"""身份驗證服務"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.core.exceptions import (
    InvalidCredentialsException,
    InvalidPasswordException,
    InvalidTokenException,
    UsernameAlreadyExistsException,
)
from src.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    get_password_hash,
    validate_password_strength,
    verify_password,
)
from src.models.user import User
from src.schemas.auth import AuthResponse, UserCreate, UserResponse


class AuthService:
    """身份驗證服務類別"""

    def __init__(self, db: Session) -> None:
        self.db = db

    def register(self, user_data: UserCreate) -> AuthResponse:
        """
        註冊新使用者

        Args:
            user_data: 使用者註冊資料

        Returns:
            AuthResponse: 認證回應（含 Token 和使用者資訊）

        Raises:
            UsernameAlreadyExistsException: 帳號已存在
            InvalidPasswordException: 密碼不符合強度要求
        """
        # 檢查帳號是否已存在
        existing_user = self.db.execute(
            select(User).where(User.username == user_data.username)
        ).scalar_one_or_none()

        if existing_user:
            raise UsernameAlreadyExistsException(user_data.username)

        # 驗證密碼強度
        is_valid, error_msg = validate_password_strength(user_data.password)
        if not is_valid:
            raise InvalidPasswordException(error_msg)

        # 建立新使用者
        user = User(
            username=user_data.username,
            password_hash=get_password_hash(user_data.password),
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)

        # 產生 Token
        return self._create_auth_response(user)

    def login(self, username: str, password: str) -> AuthResponse:
        """
        使用者登入

        Args:
            username: 帳號
            password: 密碼

        Returns:
            AuthResponse: 認證回應

        Raises:
            InvalidCredentialsException: 帳號或密碼錯誤
        """
        # 查詢使用者
        user = self.db.execute(
            select(User).where(User.username == username)
        ).scalar_one_or_none()

        if not user or not verify_password(password, user.password_hash):
            raise InvalidCredentialsException()

        # 產生 Token
        return self._create_auth_response(user)

    def refresh_token(self, refresh_token: str) -> AuthResponse:
        """
        重整存取令牌

        Args:
            refresh_token: 重整令牌

        Returns:
            AuthResponse: 新的認證回應

        Raises:
            InvalidTokenException: 令牌無效
        """
        # 解碼 Token
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise InvalidTokenException("無效的重整令牌")

        # 取得使用者
        user_id = payload.get("sub")
        if not user_id:
            raise InvalidTokenException("令牌缺少使用者資訊")

        user = self.db.execute(
            select(User).where(User.id == int(user_id))
        ).scalar_one_or_none()

        if not user:
            raise InvalidTokenException("使用者不存在")

        # 產生新 Token
        return self._create_auth_response(user)

    def get_user_by_id(self, user_id: int) -> User | None:
        """根據 ID 取得使用者"""
        return self.db.execute(
            select(User).where(User.id == user_id)
        ).scalar_one_or_none()

    def _create_auth_response(self, user: User) -> AuthResponse:
        """建立認證回應"""
        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})

        return AuthResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            token_type="bearer",
            user=UserResponse.model_validate(user),
        )
