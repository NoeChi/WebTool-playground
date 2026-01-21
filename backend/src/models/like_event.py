"""按讚事件模型"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base


class LikeEvent(Base):
    """按讚事件實體

    記錄使用者對工具的按讚，每個使用者對每個工具只能按讚一次。

    屬性:
        id: 事件唯一識別碼
        tool_id: 被按讚的工具 ID
        user_id: 按讚者 ID（必須登入）
        liked_at: 按讚時間
        tool: 被按讚的工具（關係）
        user: 按讚者（關係）
    """

    __tablename__ = "like_events"

    # 確保每個使用者對每個工具只能按讚一次
    __table_args__ = (
        UniqueConstraint("tool_id", "user_id", name="uq_like_tool_user"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    tool_id: Mapped[int] = mapped_column(
        ForeignKey("web_tools.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    liked_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False, index=True
    )

    # 關係
    tool: Mapped["WebTool"] = relationship(  # noqa: F821
        "WebTool", back_populates="like_events"
    )
    user: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="like_events"
    )

    def __repr__(self) -> str:
        return f"<LikeEvent(id={self.id}, tool_id={self.tool_id}, user_id={self.user_id})>"
