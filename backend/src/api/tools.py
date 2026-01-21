"""工具 API 端點"""
from fastapi import APIRouter, Depends, Query, Request, status
from sqlalchemy.orm import Session

from src.api.deps import CurrentUser, OptionalUser
from src.core.database import get_db
from src.schemas.click import ClickResponse
from src.schemas.like import LikeResponse, LikeStatusResponse
from src.schemas.tool import ToolCreate, ToolListResponse, ToolResponse, ToolUpdate
from src.services.click_service import ClickService
from src.services.like_service import LikeService
from src.services.tool_service import ToolService

router = APIRouter(prefix="/tools", tags=["工具"])


def get_tool_service(db: Session = Depends(get_db)) -> ToolService:
    """取得工具服務實例"""
    return ToolService(db)


def get_click_service(db: Session = Depends(get_db)) -> ClickService:
    """取得點擊服務實例"""
    return ClickService(db)


def get_like_service(db: Session = Depends(get_db)) -> LikeService:
    """取得按讚服務實例"""
    return LikeService(db)


@router.post(
    "",
    response_model=ToolResponse,
    status_code=status.HTTP_201_CREATED,
    summary="上傳工具",
    description="上傳新的網頁工具",
)
async def create_tool(
    tool_data: ToolCreate,
    current_user: CurrentUser,
    tool_service: ToolService = Depends(get_tool_service),
) -> ToolResponse:
    """
    上傳新工具

    - **url**: 工具網址（須唯一）
    - **name**: 工具名稱（1-50 字元）
    - **description**: 工具描述（1-500 字元）
    """
    return tool_service.create(tool_data, current_user)


@router.get(
    "",
    response_model=ToolListResponse,
    summary="列出工具",
    description="取得工具列表，支援分頁和排序",
)
async def list_tools(
    page: int = Query(1, ge=1, description="頁碼"),
    page_size: int = Query(20, ge=1, le=100, description="每頁數量"),
    sort_by: str = Query(
        "created_at",
        description="排序欄位",
        enum=["created_at", "total_clicks", "monthly_clicks", "total_likes"],
    ),
    order: str = Query("desc", description="排序方向", enum=["asc", "desc"]),
    current_user: OptionalUser = None,
    tool_service: ToolService = Depends(get_tool_service),
    like_service: LikeService = Depends(get_like_service),
) -> ToolListResponse:
    """
    列出工具

    支援按建立時間、總點擊次數、月點擊次數或按讚數排序。
    """
    return tool_service.list_tools(page, page_size, sort_by, order, current_user, like_service)


@router.get(
    "/{tool_id}",
    response_model=ToolResponse,
    summary="取得工具",
    description="取得指定工具的詳細資訊",
)
async def get_tool(
    tool_id: int,
    current_user: OptionalUser = None,
    tool_service: ToolService = Depends(get_tool_service),
    like_service: LikeService = Depends(get_like_service),
) -> ToolResponse:
    """取得指定工具的詳細資訊"""
    return tool_service.get_by_id(tool_id, current_user, like_service)


@router.put(
    "/{tool_id}",
    response_model=ToolResponse,
    summary="更新工具",
    description="更新指定工具的資訊（僅限上傳者）",
)
async def update_tool(
    tool_id: int,
    tool_data: ToolUpdate,
    current_user: CurrentUser,
    tool_service: ToolService = Depends(get_tool_service),
) -> ToolResponse:
    """更新工具資訊"""
    return tool_service.update(tool_id, tool_data, current_user)


@router.delete(
    "/{tool_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="刪除工具",
    description="刪除指定工具（僅限上傳者）",
)
async def delete_tool(
    tool_id: int,
    current_user: CurrentUser,
    tool_service: ToolService = Depends(get_tool_service),
) -> None:
    """刪除工具"""
    tool_service.delete(tool_id, current_user)


@router.get(
    "/user/me",
    response_model=ToolListResponse,
    summary="我的工具",
    description="取得當前使用者上傳的工具列表",
)
async def get_my_tools(
    page: int = Query(1, ge=1, description="頁碼"),
    page_size: int = Query(20, ge=1, le=100, description="每頁數量"),
    current_user: CurrentUser = None,
    tool_service: ToolService = Depends(get_tool_service),
    like_service: LikeService = Depends(get_like_service),
) -> ToolListResponse:
    """取得當前使用者的工具列表"""
    return tool_service.get_user_tools(current_user.id, page, page_size, current_user, like_service)


@router.post(
    "/{tool_id}/click",
    response_model=ClickResponse,
    summary="記錄點擊",
    description="記錄工具點擊（用於追蹤和排名）",
)
async def record_click(
    tool_id: int,
    request: Request,
    current_user: OptionalUser,
    click_service: ClickService = Depends(get_click_service),
) -> ClickResponse:
    """
    記錄工具點擊

    - 無論是否登入都會記錄點擊
    - 每次點擊都會計算，同一使用者多次點擊也會累加
    """
    # 取得客戶端 IP
    ip_address = request.client.host if request.client else "unknown"
    
    # 檢查是否有 X-Forwarded-For header（代理後的真實 IP）
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        ip_address = forwarded_for.split(",")[0].strip()

    return click_service.record_click(tool_id, ip_address, current_user)


@router.post(
    "/{tool_id}/like",
    response_model=LikeResponse,
    summary="按讚/取消按讚",
    description="切換工具的按讚狀態（需要登入）",
)
async def toggle_like(
    tool_id: int,
    current_user: CurrentUser,
    like_service: LikeService = Depends(get_like_service),
) -> LikeResponse:
    """
    切換工具按讚狀態

    - 如果尚未按讚，則按讚
    - 如果已按讚，則取消按讚
    - 需要登入才能按讚
    """
    return like_service.toggle_like(tool_id, current_user)


@router.get(
    "/{tool_id}/like",
    response_model=LikeStatusResponse,
    summary="取得按讚狀態",
    description="取得工具的按讚狀態",
)
async def get_like_status(
    tool_id: int,
    current_user: OptionalUser,
    like_service: LikeService = Depends(get_like_service),
) -> LikeStatusResponse:
    """
    取得工具按讚狀態

    - 返回工具的總按讚數
    - 如果已登入，返回當前使用者是否已按讚
    """
    return like_service.get_like_status(tool_id, current_user)
