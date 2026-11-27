"""SQLAlchemy 模型：#3041 会员空间平台 · 空间介绍数据表三表迁移。

任务编码：S4-SITE-012。平台验收标准逐字见各测试文件头。

本单新建 3 张表（迁移 0001 只建这三张表）：
- ``site_space``：空间介绍主表。slug、name、floor_label、area_sqm（整数）、
  capacity_min、capacity_max、space_type（枚举 6 项）、summary（不超过 80 字）、
  description（富文本）、cover_media_id、sort_order、status。
- ``site_space_facility``：空间设施。space_id、facility_code（枚举 12 项）、note。
- ``site_space_gallery``：空间图集。space_id、media_id、sort_order、caption。

官网不展示价格，三表均不设价格字段。capacity_min 不得大于 capacity_max
（检查约束 ``ck_space_capacity_range``）。三表均含统一业务字段。

业务表通用字段：id（UUID）、org_id、site_id、created_at、created_by、
updated_at、deleted_at（软删除）。金额一律以“分”存整数（本单无金额字段）。
配置与密钥只从环境变量读取。

测试数据全部虚构，不出现任何真实客户名称与真实个人信息。

关于 status 取值：任务只写 status 字段、未枚举取值；样品取
draft / published / archived 三态（见 docs/FIELD-DICTIONARY.md），
待核心团队确认，属已知假设，已列入提案问题清单。
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    MetaData,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}

#: 空间类型枚举（任务描述逐字，6 项）。
SPACE_TYPES = (
    "open_desk",
    "private_office",
    "meeting_room",
    "event_hall",
    "lounge",
    "podcast_studio",
)

#: 设施编码枚举（任务描述逐字，12 项）。
FACILITY_CODES = (
    "projector",
    "whiteboard",
    "video_conf",
    "phone_booth",
    "coffee",
    "locker",
    "shower",
    "accessible_toilet",
    "printer",
    "wifi",
    "parking",
    "mother_room",
)

#: 空间状态（任务未枚举取值；样品假设三态，见模块 docstring）。
SPACE_STATUSES = ("draft", "published", "archived")


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention=NAMING_CONVENTION)


def _now() -> datetime:
    return datetime.now(timezone.utc)


class SiteSpace(Base):
    """空间介绍主表：一个空间一行。"""

    __tablename__ = "site_space"
    __table_args__ = (
        UniqueConstraint("slug", name="uq_site_space_slug"),
        CheckConstraint(
            "space_type IN ('open_desk', 'private_office', 'meeting_room', "
            "'event_hall', 'lounge', 'podcast_studio')",
            name="ck_space_space_type_values",
        ),
        CheckConstraint(
            "status IN ('draft', 'published', 'archived')",
            name="ck_space_status_values",
        ),
        CheckConstraint(
            "capacity_min <= capacity_max",
            name="ck_space_capacity_range",
        ),
        CheckConstraint(
            "summary IS NULL OR length(summary) <= 80",
            name="ck_space_summary_max_80",
        ),
        Index("ix_space_space_type", "space_type"),
        Index("ix_space_status", "status"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    org_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    site_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    slug: Mapped[str] = mapped_column(String(128), nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False)
    floor_label: Mapped[str | None] = mapped_column(String(64), nullable=True)
    area_sqm: Mapped[int | None] = mapped_column(Integer, nullable=True)
    capacity_min: Mapped[int] = mapped_column(Integer, nullable=False)
    capacity_max: Mapped[int] = mapped_column(Integer, nullable=False)
    space_type: Mapped[str] = mapped_column(String(32), nullable=False)
    summary: Mapped[str | None] = mapped_column(String(256), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_media_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="draft")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )
    created_by: Mapped[str] = mapped_column(String(64), nullable=False, default="system")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now, onupdate=_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class SiteSpaceFacility(Base):
    """空间设施表：一个空间可挂多个设施编码。"""

    __tablename__ = "site_space_facility"
    __table_args__ = (
        UniqueConstraint(
            "space_id", "facility_code", name="uq_space_facility_space_code"
        ),
        CheckConstraint(
            "facility_code IN ('projector', 'whiteboard', 'video_conf', "
            "'phone_booth', 'coffee', 'locker', 'shower', 'accessible_toilet', "
            "'printer', 'wifi', 'parking', 'mother_room')",
            name="ck_facility_code_values",
        ),
        Index("ix_facility_space_id", "space_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    org_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    site_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    space_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("site_space.id"), nullable=False
    )
    facility_code: Mapped[str] = mapped_column(String(32), nullable=False)
    note: Mapped[str | None] = mapped_column(String(512), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )
    created_by: Mapped[str] = mapped_column(String(64), nullable=False, default="system")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now, onupdate=_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )


class SiteSpaceGallery(Base):
    """空间图集表：一个空间可挂多张图，按 sort_order 排序。"""

    __tablename__ = "site_space_gallery"
    __table_args__ = (
        Index("ix_gallery_space_id", "space_id"),
        Index("ix_gallery_space_order", "space_id", "sort_order"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    org_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    site_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    space_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("site_space.id"), nullable=False
    )
    media_id: Mapped[uuid.UUID] = mapped_column(Uuid, nullable=False)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    caption: Mapped[str | None] = mapped_column(String(256), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now
    )
    created_by: Mapped[str] = mapped_column(String(64), nullable=False, default="system")
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=_now, onupdate=_now
    )
    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
