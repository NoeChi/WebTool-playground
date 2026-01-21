"""初始資料庫遷移 - 建立所有基本表格

Revision ID: 001_initial
Revises: 
Create Date: 2026-01-05

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 建立 users 表
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("username", sa.String(length=50), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_user_username", "users", ["username"], unique=True)

    # 建立 web_tools 表
    op.create_table(
        "web_tools",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=False),
        sa.Column("uploader_id", sa.Integer(), nullable=False),
        sa.Column("total_clicks", sa.Integer(), server_default="0", nullable=False),
        sa.Column("monthly_clicks", sa.Integer(), server_default="0", nullable=False),
        sa.Column("total_likes", sa.Integer(), server_default="0", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["uploader_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    # URL 索引（取前 255 字元以符合 MariaDB 索引限制）
    op.create_index("idx_tool_url", "web_tools", [sa.text("url(255)")], unique=True)
    op.create_index("idx_tool_uploader", "web_tools", ["uploader_id"])
    op.create_index(
        "idx_tool_total_clicks", "web_tools", [sa.text("total_clicks DESC")]
    )
    op.create_index(
        "idx_tool_monthly_clicks", "web_tools", [sa.text("monthly_clicks DESC")]
    )
    op.create_index(
        "idx_tool_total_likes", "web_tools", [sa.text("total_likes DESC")]
    )
    op.create_index("idx_tool_created", "web_tools", [sa.text("created_at DESC")])

    # 建立 click_events 表
    op.create_table(
        "click_events",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("tool_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=True),
        sa.Column("ip_address", sa.String(length=45), nullable=False),
        sa.Column(
            "clicked_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["tool_id"],
            ["web_tools.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("idx_click_tool", "click_events", ["tool_id"])
    op.create_index("idx_click_user", "click_events", ["user_id"])
    op.create_index("idx_click_time", "click_events", [sa.text("clicked_at DESC")])
    # 複合索引用於速率限制查詢
    op.create_index(
        "idx_click_rate_limit",
        "click_events",
        ["tool_id", "ip_address", "clicked_at"],
    )

    # 建立 like_events 表
    op.create_table(
        "like_events",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("tool_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column(
            "liked_at",
            sa.DateTime(),
            server_default=sa.text("CURRENT_TIMESTAMP"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["tool_id"],
            ["web_tools.id"],
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.id"],
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        # 確保每個使用者對每個工具只能按讚一次
        sa.UniqueConstraint("tool_id", "user_id", name="uq_like_tool_user"),
    )
    op.create_index("idx_like_tool", "like_events", ["tool_id"])
    op.create_index("idx_like_user", "like_events", ["user_id"])
    op.create_index("idx_like_created", "like_events", [sa.text("liked_at DESC")])


def downgrade() -> None:
    # 刪除所有表（反向順序）
    # 如果先刪 users，會因為外鍵依賴而失敗。所以要從最後建立的表開始刪
    op.drop_table("like_events")
    op.drop_table("click_events")
    op.drop_table("web_tools")
    op.drop_table("users")
