"""標準錯誤回應格式模組"""
from fastapi import HTTPException, status


class AppException(HTTPException):
    """應用程式自訂例外基底類別"""

    def __init__(
        self,
        status_code: int,
        error_code: str,
        message: str,
        details: dict | None = None,
    ) -> None:
        self.error_code = error_code
        self.message = message
        self.details = details or {}
        super().__init__(
            status_code=status_code,
            detail={
                "error_code": error_code,
                "message": message,
                "details": details,
            },
        )


# 認證相關例外
class InvalidCredentialsException(AppException):
    """無效的認證資訊"""

    def __init__(self, message: str = "帳號或密碼錯誤") -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTH_INVALID_CREDENTIALS",
            message=message,
        )


class TokenExpiredException(AppException):
    """令牌已過期"""

    def __init__(self, message: str = "認證令牌已過期，請重新登入") -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTH_TOKEN_EXPIRED",
            message=message,
        )


class InvalidTokenException(AppException):
    """無效的令牌"""

    def __init__(self, message: str = "無效的認證令牌") -> None:
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code="AUTH_INVALID_TOKEN",
            message=message,
        )


class UnauthorizedException(AppException):
    """未授權存取"""

    def __init__(self, message: str = "您沒有權限執行此操作") -> None:
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="AUTH_UNAUTHORIZED",
            message=message,
        )


# 使用者相關例外
class UserNotFoundException(AppException):
    """使用者不存在"""

    def __init__(self, message: str = "找不到該使用者") -> None:
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="USER_NOT_FOUND",
            message=message,
        )


class UsernameAlreadyExistsException(AppException):
    """使用者名稱已存在"""

    def __init__(self, username: str) -> None:
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code="USER_USERNAME_EXISTS",
            message=f"帳號 '{username}' 已被使用",
            details={"username": username},
        )


class InvalidPasswordException(AppException):
    """密碼不符合強度要求"""

    def __init__(self, message: str) -> None:
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code="USER_INVALID_PASSWORD",
            message=message,
        )


# 工具相關例外
class ToolNotFoundException(AppException):
    """工具不存在"""

    def __init__(self, tool_id: int | None = None) -> None:
        message = "找不到該工具"
        details = {}
        if tool_id:
            details["tool_id"] = tool_id
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code="TOOL_NOT_FOUND",
            message=message,
            details=details,
        )


class ToolURLAlreadyExistsException(AppException):
    """工具網址已存在"""

    def __init__(self, url: str, existing_tool_id: int) -> None:
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code="TOOL_URL_EXISTS",
            message="此網址已被其他工具使用",
            details={
                "url": url,
                "existing_tool_id": existing_tool_id,
            },
        )


class ToolOwnershipException(AppException):
    """非工具擁有者"""

    def __init__(self, message: str = "您不是此工具的上傳者，無法執行此操作") -> None:
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            error_code="TOOL_NOT_OWNER",
            message=message,
        )


# 速率限制例外
class RateLimitExceededException(AppException):
    """超過速率限制"""

    def __init__(self, message: str = "操作過於頻繁，請稍後再試") -> None:
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            error_code="RATE_LIMIT_EXCEEDED",
            message=message,
        )


# 驗證例外
class ValidationException(AppException):
    """資料驗證失敗"""

    def __init__(self, message: str, details: dict | None = None) -> None:
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code="VALIDATION_ERROR",
            message=message,
            details=details,
        )
