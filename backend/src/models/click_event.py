"""點擊事件模型"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base


class ClickEvent(Base):
    """點擊事件實體

    記錄每次工具點擊，用於速率限制和分析。

    屬性:
        id: 事件唯一識別碼
        tool_id: 被點擊的工具 ID
        user_id: 點擊者 ID（可選，未登入為 NULL）
        ip_address: 點擊者 IP 地址
        clicked_at: 點擊時間
        tool: 被點擊的工具（關係）
        user: 點擊者（關係，可選）
    """

    __tablename__ = "click_events"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tool_id: Mapped[int] = mapped_column(
        ForeignKey("web_tools.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int | None] = mapped_column(
        ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True
    )
    ip_address: Mapped[str] = mapped_column(String(45), nullable=False)  # 支援 IPv6
    clicked_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False, index=True
    )

    # 關係
    tool: Mapped["WebTool"] = relationship(  # noqa: F821
        "WebTool", back_populates="click_events"
    )
    user: Mapped["User | None"] = relationship(  # noqa: F821
        "User", back_populates="click_events"
    )

    def __repr__(self) -> str:
        return f"<ClickEvent(id={self.id}, tool_id={self.tool_id}, ip='{self.ip_address}')>"
