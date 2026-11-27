"""通用字段与范围边界：统一业务字段齐全、slug 唯一、不设价格字段。

任务描述逐字依据：
- 业务表统一含 id(UUID)、org_id、site_id、created_at、created_by、updated_at、
  deleted_at（软删除）
- 官网不展示价格，表中不设价格字段
"""

from __future__ import annotations

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

from src.space_tables.models import (
    SiteSpace,
    SiteSpaceFacility,
    SiteSpaceGallery,
)
from tests.conftest import make_space

COMMON_FIELDS = {
    "id", "org_id", "site_id", "created_at", "created_by",
    "updated_at", "deleted_at",
}


def test_common_fields_present_on_all_tables():
    """三张表都含统一业务字段。"""
    for model in (SiteSpace, SiteSpaceFacility, SiteSpaceGallery):
        cols = set(inspect(model).columns.keys())
        assert COMMON_FIELDS <= cols, f"{model.__tablename__} 缺通用字段：{COMMON_FIELDS - cols}"


def test_no_price_column_on_any_table():
    """三张表均不设价格字段（官网不展示价格）。"""
    for model in (SiteSpace, SiteSpaceFacility, SiteSpaceGallery):
        cols = set(inspect(model).columns.keys())
        assert not {c for c in cols if "price" in c}, f"{model.__tablename__} 含价格字段：{cols}"


def test_slug_unique(session):
    """同一 slug 写两遍，第二遍失败。"""
    session.add(make_space(slug="dup-slug"))
    session.commit()
    session.add(make_space(slug="dup-slug", name="另一虚构空间"))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_soft_delete_field_defaults_null(session):
    """新建行 deleted_at 为空（未软删）。"""
    space = make_space()
    session.add(space)
    session.commit()
    assert space.deleted_at is None
    assert space.created_at is not None
    assert space.updated_at is not None


def test_facility_same_code_twice_on_same_space_rejected(session):
    """同一空间挂两次同一设施编码失败（唯一约束）。"""
    from tests.conftest import ORG_A, SITE_A

    space = make_space()
    session.add(space)
    session.commit()
    for _ in range(2):
        session.add(
            SiteSpaceFacility(
                org_id=ORG_A, site_id=SITE_A, space_id=space.id,
                facility_code="wifi", note=None,
            )
        )
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()
