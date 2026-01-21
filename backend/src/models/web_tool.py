"""網頁工具模型"""
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base


class WebTool(Base):
    """網頁工具實體

    代表使用者上傳的網頁工具。

    屬性:
        id: 工具唯一識別碼
        url: 工具網址（唯一）
        name: 工具名稱
        description: 工具描述
        uploader_id: 上傳者 ID
        total_clicks: 總點擊次數
        monthly_clicks: 當月點擊次數
        total_likes: 總按讚數
        created_at: 上傳時間
        updated_at: 最後更新時間
        uploader: 上傳者（關係）
        click_events: 點擊事件列表（關係）
        like_events: 按讚事件列表（關係）
    """

    __tablename__ = "web_tools"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    url: Mapped[str] = mapped_column(
        String(2048), unique=True, nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    uploader_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    total_clicks: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    monthly_clicks: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_likes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False, index=True
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), onupdate=func.now(), nullable=False
    )

    # 關係
    uploader: Mapped["User"] = relationship(  # noqa: F821
        "User", back_populates="tools"
    )
    click_events: Mapped[list["ClickEvent"]] = relationship(  # noqa: F821
        "ClickEvent", back_populates="tool", lazy="selectin", cascade="all, delete-orphan"
    )
    like_events: Mapped[list["LikeEvent"]] = relationship(  # noqa: F821
        "LikeEvent", back_populates="tool", lazy="selectin", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<WebTool(id={self.id}, name='{self.name}', url='{self.url[:50]}...')>"
