"""點擊服務"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.core.exceptions import ToolNotFoundException
from src.models.click_event import ClickEvent
from src.models.user import User
from src.models.web_tool import WebTool
from src.schemas.click import ClickResponse


class ClickService:
    """點擊服務類別"""

    def __init__(self, db: Session) -> None:
        self.db = db

    def record_click(
        self,
        tool_id: int,
        ip_address: str,
        user: User | None = None,
    ) -> ClickResponse:
        """
        記錄工具點擊

        Args:
            tool_id: 工具 ID
            ip_address: 點擊者 IP
            user: 點擊者（如已登入）

        Returns:
            ClickResponse: 點擊回應

        Raises:
            ToolNotFoundException: 工具不存在
        """
        # 檢查工具是否存在
        tool = self.db.execute(
            select(WebTool).where(WebTool.id == tool_id)
        ).scalar_one_or_none()

        if not tool:
            raise ToolNotFoundException(tool_id)

        # 記錄點擊事件（不再檢查速率限制，每次點擊都計算）
        click_event = ClickEvent(
            tool_id=tool_id,
            user_id=user.id if user else None,
            ip_address=ip_address,
        )
        self.db.add(click_event)

        # 更新工具點擊計數
        tool.total_clicks += 1
        tool.monthly_clicks += 1

        self.db.commit()

        return ClickResponse(
            success=True,
            message="點擊已記錄",
            total_clicks=tool.total_clicks,
            monthly_clicks=tool.monthly_clicks,
        )

    def reset_monthly_clicks(self) -> int:
        """
        重置所有工具的月點擊數（每月第一天執行）

        Returns:
            int: 重置的工具數量
        """
        result = self.db.execute(
            select(WebTool).where(WebTool.monthly_clicks > 0)
        )
        tools = result.scalars().all()

        count = 0
        for tool in tools:
            tool.monthly_clicks = 0
            count += 1

        if count > 0:
            self.db.commit()

        return count

