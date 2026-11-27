"""AC3：种子数据中 6 种 space_type 各有 1 个空间（查询结果截图或测试）

平台验收标准第 3 条（逐字）：
“种子数据中 6 种 space_type 各有 1 个空间（查询结果截图或测试）”

本文件即该条的测试版证据：跑种子脚本后按 space_type 分组计数，
6 种类型各 1 个空间；同时核对设施与图集行数与种子清单一致。
"""

from __future__ import annotations

from sqlalchemy import func

from src.space_tables.models import (
    SPACE_TYPES,
    SiteSpace,
    SiteSpaceFacility,
    SiteSpaceGallery,
)
from src.space_tables.seed import SEED_SPACES, seed


def test_seed_six_types_each_one(session):
    """种子跑完：6 种 space_type 各有 1 个空间。"""
    inserted = seed(session)
    assert inserted["spaces"] == 6
    counts = dict(
        session.query(SiteSpace.space_type, func.count())
        .group_by(SiteSpace.space_type)
        .all()
    )
    assert set(counts) == set(SPACE_TYPES), f"6 种 space_type 不全：{counts}"
    assert all(v == 1 for v in counts.values()), f"6 种 space_type 各有 1 个空间不成立：{counts}"


def test_seed_facilities_and_gallery_match_list(session):
    """设施与图集行数与种子清单一致（每空间的设施编码与图张数）。"""
    seed(session)
    expected_facilities = sum(len(item["facilities"]) for item in SEED_SPACES)
    expected_gallery = sum(item["gallery_count"] for item in SEED_SPACES)
    assert session.query(SiteSpaceFacility).count() == expected_facilities
    assert session.query(SiteSpaceGallery).count() == expected_gallery
    # 每个空间至少挂 1 个设施、1 张图。
    for item in SEED_SPACES:
        space = session.query(SiteSpace).filter_by(slug=item["slug"]).one()
        assert (
            session.query(SiteSpaceFacility).filter_by(space_id=space.id).count()
            == len(item["facilities"])
        )
        assert (
            session.query(SiteSpaceGallery).filter_by(space_id=space.id).count()
            == item["gallery_count"]
        )


def test_seed_idempotent(session):
    """种子幂等：跑两遍仍是 6 个空间，不重复插入。"""
    first = seed(session)
    second = seed(session)
    assert first["spaces"] == 6
    assert second["spaces"] == 0
    assert session.query(SiteSpace).count() == 6
