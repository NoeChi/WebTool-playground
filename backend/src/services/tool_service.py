"""工具服務"""
from math import ceil
from typing import TYPE_CHECKING

from sqlalchemy import desc, func, select
from sqlalchemy.orm import Session, joinedload

from src.core.exceptions import (
    ToolNotFoundException,
    ToolOwnershipException,
    ToolURLAlreadyExistsException,
)
from src.models.user import User
from src.models.web_tool import WebTool
from src.schemas.tool import ToolCreate, ToolListResponse, ToolResponse, ToolUpdate

if TYPE_CHECKING:
    from src.services.like_service import LikeService


class ToolService:
    """工具服務類別"""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, tool_data: ToolCreate, uploader: User) -> ToolResponse:
        """
        建立新工具

        Args:
            tool_data: 工具建立資料
            uploader: 上傳者

        Returns:
            ToolResponse: 建立的工具

        Raises:
            ToolURLAlreadyExistsException: 網址已存在
        """
        # 檢查 URL 是否已存在
        existing_tool = self.db.execute(
            select(WebTool).where(WebTool.url == tool_data.url)
        ).scalar_one_or_none()

        if existing_tool:
            raise ToolURLAlreadyExistsException(tool_data.url, existing_tool.id)

        # 建立工具
        tool = WebTool(
            url=tool_data.url,
            name=tool_data.name,
            description=tool_data.description,
            uploader_id=uploader.id,
        )
        self.db.add(tool)
        self.db.commit()
        self.db.refresh(tool)

        return ToolResponse.model_validate(tool)

    def get_by_id(
        self,
        tool_id: int,
        current_user: User | None = None,
        like_service: "LikeService | None" = None,
    ) -> ToolResponse:
        """
        根據 ID 取得工具

        Raises:
            ToolNotFoundException: 工具不存在
        """
        tool = self.db.execute(
            select(WebTool)
            .options(joinedload(WebTool.uploader))
            .where(WebTool.id == tool_id)
        ).scalar_one_or_none()

        if not tool:
            raise ToolNotFoundException(tool_id)

        response = ToolResponse.model_validate(tool)
        
        # 設置 user_liked
        if current_user and like_service:
            response.user_liked = like_service.check_user_liked(tool_id, current_user.id)

        return response

    def update(
        self, tool_id: int, tool_data: ToolUpdate, current_user: User
    ) -> ToolResponse:
        """
        更新工具

        Args:
            tool_id: 工具 ID
            tool_data: 更新資料
            current_user: 當前使用者

        Raises:
            ToolNotFoundException: 工具不存在
            ToolOwnershipException: 非工具擁有者
        """
        tool = self.db.execute(
            select(WebTool)
            .options(joinedload(WebTool.uploader))
            .where(WebTool.id == tool_id)
        ).scalar_one_or_none()

        if not tool:
            raise ToolNotFoundException(tool_id)

        if tool.uploader_id != current_user.id:
            raise ToolOwnershipException()

        # 更新欄位
        if tool_data.name is not None:
            tool.name = tool_data.name
        if tool_data.description is not None:
            tool.description = tool_data.description

        self.db.commit()
        self.db.refresh(tool)

        return ToolResponse.model_validate(tool)

    def delete(self, tool_id: int, current_user: User) -> None:
        """
        刪除工具

        Raises:
            ToolNotFoundException: 工具不存在
            ToolOwnershipException: 非工具擁有者
        """
        tool = self.db.execute(
            select(WebTool).where(WebTool.id == tool_id)
        ).scalar_one_or_none()

        if not tool:
            raise ToolNotFoundException(tool_id)

        if tool.uploader_id != current_user.id:
            raise ToolOwnershipException()

        self.db.delete(tool)
        self.db.commit()

    def list_tools(
        self,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "created_at",
        order: str = "desc",
        current_user: User | None = None,
        like_service: "LikeService | None" = None,
    ) -> ToolListResponse:
        """
        列出工具

        Args:
            page: 頁碼（從 1 開始）
            page_size: 每頁數量
            sort_by: 排序欄位（created_at, total_clicks, monthly_clicks, total_likes）
            order: 排序方向（asc, desc）
            current_user: 當前使用者（可選）
            like_service: 按讚服務（可選）

        Returns:
            ToolListResponse: 分頁工具列表
        """
        # 驗證參數
        page = max(1, page)
        page_size = max(1, min(100, page_size))

        # 基礎查詢
        query = select(WebTool).options(joinedload(WebTool.uploader))

        # 排序
        if sort_by == "total_clicks":
            order_column = WebTool.total_clicks
        elif sort_by == "monthly_clicks":
            order_column = WebTool.monthly_clicks
        elif sort_by == "total_likes":
            order_column = WebTool.total_likes
        else:
            order_column = WebTool.created_at

        if order == "asc":
            query = query.order_by(order_column)
        else:
            query = query.order_by(desc(order_column))

        # 次要排序（相同值時按建立時間降序）
        if sort_by != "created_at":
            query = query.order_by(desc(WebTool.created_at))

        # 總數
        total = self.db.execute(select(func.count(WebTool.id))).scalar() or 0

        # 分頁
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        tools = self.db.execute(query).scalars().unique().all()

        # 取得使用者已按讚的工具 ID 集合
        user_liked_ids: set[int] = set()
        if current_user and like_service:
            tool_ids = [t.id for t in tools]
            user_liked_ids = like_service.get_user_liked_tool_ids(current_user.id, tool_ids)

        # 計算排名（如果按點擊或按讚排序）
        items = []
        for i, tool in enumerate(tools):
            tool_response = ToolResponse.model_validate(tool)
            if sort_by in ("total_clicks", "monthly_clicks", "total_likes"):
                tool_response.rank = offset + i + 1
            tool_response.user_liked = tool.id in user_liked_ids
            items.append(tool_response)

        return ToolListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=ceil(total / page_size) if total > 0 else 1,
        )

    def get_user_tools(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        current_user: User | None = None,
        like_service: "LikeService | None" = None,
    ) -> ToolListResponse:
        """取得使用者上傳的工具列表"""
        page = max(1, page)
        page_size = max(1, min(100, page_size))

        # 基礎查詢
        base_query = select(WebTool).where(WebTool.uploader_id == user_id)

        # 總數
        total = self.db.execute(
            select(func.count()).select_from(base_query.subquery())
        ).scalar() or 0

        # 分頁和排序
        query = (
            base_query
            .options(joinedload(WebTool.uploader))
            .order_by(desc(WebTool.created_at))
            .offset((page - 1) * page_size)
            .limit(page_size)
        )

        tools = self.db.execute(query).scalars().unique().all()

        # 取得使用者已按讚的工具 ID 集合
        user_liked_ids: set[int] = set()
        if current_user and like_service:
            tool_ids = [t.id for t in tools]
            user_liked_ids = like_service.get_user_liked_tool_ids(current_user.id, tool_ids)

        items = []
        for tool in tools:
            tool_response = ToolResponse.model_validate(tool)
            tool_response.user_liked = tool.id in user_liked_ids
            items.append(tool_response)

        return ToolListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=ceil(total / page_size) if total > 0 else 1,
        )
