"""使用者模型"""
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.core.database import Base


class User(Base):
    """使用者實體

    代表已註冊的平台使用者。

    屬性:
        id: 使用者唯一識別碼
        username: 使用者帳號（唯一）
        password_hash: bcrypt 雜湊密碼
        created_at: 註冊時間
        tools: 使用者上傳的工具列表（關係）
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=func.now(), nullable=False
    )

    # 關係
    tools: Mapped[list["WebTool"]] = relationship(  # noqa: F821
        "WebTool", back_populates="uploader", lazy="selectin"
    )
    click_events: Mapped[list["ClickEvent"]] = relationship(  # noqa: F821
        "ClickEvent", back_populates="user", lazy="selectin"
    )
    like_events: Mapped[list["LikeEvent"]] = relationship(  # noqa: F821
        "LikeEvent", back_populates="user", lazy="selectin"
    )

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}')>"
