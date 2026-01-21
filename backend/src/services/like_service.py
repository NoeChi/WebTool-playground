"""按讚服務"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.core.exceptions import ToolNotFoundException
from src.models.like_event import LikeEvent
from src.models.user import User
from src.models.web_tool import WebTool
from src.schemas.like import LikeResponse, LikeStatusResponse


class LikeService:
    """按讚服務類別"""

    def __init__(self, db: Session) -> None:
        self.db = db

    def toggle_like(
        self,
        tool_id: int,
        user: User,
    ) -> LikeResponse:
        """
        切換工具按讚狀態（按讚/取消按讚）

        Args:
            tool_id: 工具 ID
            user: 按讚者

        Returns:
            LikeResponse: 按讚回應

        Raises:
            ToolNotFoundException: 工具不存在
        """
        # 檢查工具是否存在
        tool = self.db.execute(
            select(WebTool).where(WebTool.id == tool_id)
        ).scalar_one_or_none()

        if not tool:
            raise ToolNotFoundException(tool_id)

        # 檢查是否已經按讚
        existing_like = self.db.execute(
            select(LikeEvent).where(
                LikeEvent.tool_id == tool_id,
                LikeEvent.user_id == user.id,
            )
        ).scalar_one_or_none()

        if existing_like:
            # 取消按讚
            self.db.delete(existing_like)
            tool.total_likes = max(0, tool.total_likes - 1)
            self.db.commit()

            return LikeResponse(
                success=True,
                message="已取消按讚",
                liked=False,
                total_likes=tool.total_likes,
            )
        else:
            # 新增按讚
            like_event = LikeEvent(
                tool_id=tool_id,
                user_id=user.id,
            )
            self.db.add(like_event)
            tool.total_likes += 1
            self.db.commit()

            return LikeResponse(
                success=True,
                message="按讚成功",
                liked=True,
                total_likes=tool.total_likes,
            )

    def get_like_status(
        self,
        tool_id: int,
        user: User | None = None,
    ) -> LikeStatusResponse:
        """
        取得工具的按讚狀態

        Args:
            tool_id: 工具 ID
            user: 當前使用者（可選）

        Returns:
            LikeStatusResponse: 按讚狀態回應

        Raises:
            ToolNotFoundException: 工具不存在
        """
        # 檢查工具是否存在
        tool = self.db.execute(
            select(WebTool).where(WebTool.id == tool_id)
        ).scalar_one_or_none()

        if not tool:
            raise ToolNotFoundException(tool_id)

        # 檢查當前使用者是否已按讚
        liked = False
        if user:
            existing_like = self.db.execute(
                select(LikeEvent).where(
                    LikeEvent.tool_id == tool_id,
                    LikeEvent.user_id == user.id,
                )
            ).scalar_one_or_none()
            liked = existing_like is not None

        return LikeStatusResponse(
            liked=liked,
            total_likes=tool.total_likes,
        )

    def check_user_liked(self, tool_id: int, user_id: int) -> bool:
        """
        檢查使用者是否已按讚某工具

        Args:
            tool_id: 工具 ID
            user_id: 使用者 ID

        Returns:
            bool: 是否已按讚
        """
        existing_like = self.db.execute(
            select(LikeEvent).where(
                LikeEvent.tool_id == tool_id,
                LikeEvent.user_id == user_id,
            )
        ).scalar_one_or_none()
        return existing_like is not None

    def get_user_liked_tool_ids(self, user_id: int, tool_ids: list[int]) -> set[int]:
        """
        取得使用者已按讚的工具 ID 集合

        Args:
            user_id: 使用者 ID
            tool_ids: 要檢查的工具 ID 列表

        Returns:
            set[int]: 已按讚的工具 ID 集合
        """
        if not tool_ids:
            return set()

        result = self.db.execute(
            select(LikeEvent.tool_id).where(
                LikeEvent.user_id == user_id,
                LikeEvent.tool_id.in_(tool_ids),
            )
        )
        return {row[0] for row in result.all()}
