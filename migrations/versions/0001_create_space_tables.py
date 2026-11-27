"""create site_space + site_space_facility + site_space_gallery

Revision ID: 0001
Revises:
Create Date: 2026-11-27

任务编码：S4-SITE-012。对应平台验收标准（#3041，逐字）：
1. upgrade 与 downgrade 均成功，alembic check 无漂移
2. capacity_min 大于 capacity_max 的记录写入失败（测试通过）
3. 种子数据中 6 种 space_type 各有 1 个空间（查询结果截图或测试）

DDL 与 src/space_tables/models.py 的定义逐字一致，alembic check
用模型 metadata 做真比对。三张表都是本次迁移创建的，downgrade
是 upgrade 的精确逆操作。
"""

from alembic import op
import sqlalchemy as sa

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "site_space",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("org_id", sa.Uuid(), nullable=False),
        sa.Column("site_id", sa.Uuid(), nullable=False),
        sa.Column("slug", sa.String(length=128), nullable=False),
        sa.Column("name", sa.String(length=128), nullable=False),
        sa.Column("floor_label", sa.String(length=64), nullable=True),
        sa.Column("area_sqm", sa.Integer(), nullable=True),
        sa.Column("capacity_min", sa.Integer(), nullable=False),
        sa.Column("capacity_max", sa.Integer(), nullable=False),
        sa.Column("space_type", sa.String(length=32), nullable=False),
        sa.Column("summary", sa.String(length=256), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("cover_media_id", sa.Uuid(), nullable=True),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(length=64), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "space_type IN ('open_desk', 'private_office', 'meeting_room', "
            "'event_hall', 'lounge', 'podcast_studio')",
            name="ck_space_space_type_values",
        ),
        sa.CheckConstraint(
            "status IN ('draft', 'published', 'archived')",
            name="ck_space_status_values",
        ),
        sa.CheckConstraint(
            "capacity_min <= capacity_max",
            name="ck_space_capacity_range",
        ),
        sa.CheckConstraint(
            "summary IS NULL OR length(summary) <= 80",
            name="ck_space_summary_max_80",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("slug", name="uq_site_space_slug"),
    )
    op.create_index("ix_space_space_type", "site_space", ["space_type"])
    op.create_index("ix_space_status", "site_space", ["status"])
    op.create_table(
        "site_space_facility",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("org_id", sa.Uuid(), nullable=False),
        sa.Column("site_id", sa.Uuid(), nullable=False),
        sa.Column("space_id", sa.Uuid(), nullable=False),
        sa.Column("facility_code", sa.String(length=32), nullable=False),
        sa.Column("note", sa.String(length=512), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(length=64), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.CheckConstraint(
            "facility_code IN ('projector', 'whiteboard', 'video_conf', "
            "'phone_booth', 'coffee', 'locker', 'shower', 'accessible_toilet', "
            "'printer', 'wifi', 'parking', 'mother_room')",
            name="ck_facility_code_values",
        ),
        sa.ForeignKeyConstraint(["space_id"], ["site_space.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "space_id", "facility_code", name="uq_space_facility_space_code"
        ),
    )
    op.create_index("ix_facility_space_id", "site_space_facility", ["space_id"])
    op.create_table(
        "site_space_gallery",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("org_id", sa.Uuid(), nullable=False),
        sa.Column("site_id", sa.Uuid(), nullable=False),
        sa.Column("space_id", sa.Uuid(), nullable=False),
        sa.Column("media_id", sa.Uuid(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("caption", sa.String(length=256), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.String(length=64), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["space_id"], ["site_space.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_gallery_space_id", "site_space_gallery", ["space_id"])
    op.create_index(
        "ix_gallery_space_order", "site_space_gallery", ["space_id", "sort_order"]
    )


def downgrade() -> None:
    # downgrade 是 upgrade 的精确逆操作：三张表都是本次迁移创建的。
    op.drop_index("ix_gallery_space_order", table_name="site_space_gallery")
    op.drop_index("ix_gallery_space_id", table_name="site_space_gallery")
    op.drop_table("site_space_gallery")
    op.drop_index("ix_facility_space_id", table_name="site_space_facility")
    op.drop_table("site_space_facility")
    op.drop_index("ix_space_status", table_name="site_space")
    op.drop_index("ix_space_space_type", table_name="site_space")
    op.drop_table("site_space")
