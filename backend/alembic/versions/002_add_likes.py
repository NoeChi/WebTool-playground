"""新增按讚功能

Revision ID: 002_add_likes
Revises: 001_initial
Create Date: 2026-01-21

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "002_add_likes"
down_revision: Union[str, None] = "001_initial"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 在 web_tools 表新增 total_likes 欄位
    op.add_column(
        "web_tools",
        sa.Column("total_likes", sa.Integer(), server_default="0", nullable=False),
    )
    
    # 建立 total_likes 索引
    op.create_index(
        "idx_tool_total_likes", "web_tools", [sa.text("total_likes DESC")]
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
    # 刪除 like_events 表
    op.drop_index("idx_like_created", table_name="like_events")
    op.drop_index("idx_like_user", table_name="like_events")
    op.drop_index("idx_like_tool", table_name="like_events")
    op.drop_table("like_events")
    
    # 刪除 total_likes 索引和欄位
    op.drop_index("idx_tool_total_likes", table_name="web_tools")
    op.drop_column("web_tools", "total_likes")
