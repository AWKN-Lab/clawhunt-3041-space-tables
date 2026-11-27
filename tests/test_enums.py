"""枚举与字段约束：space_type 6 项、facility_code 12 项、summary 不超过 80 字。

任务描述逐字依据：
- space_type 枚举 open_desk/private_office/meeting_room/event_hall/lounge/podcast_studio
- facility_code 枚举共 12 项：projector、whiteboard、video_conf、phone_booth、coffee、
  locker、shower、accessible_toilet、printer、wifi、parking、mother_room
- summary 不超过 80 字
"""

from __future__ import annotations

import pytest
from sqlalchemy.exc import IntegrityError

from src.space_tables.models import FACILITY_CODES, SPACE_TYPES, SiteSpaceFacility
from tests.conftest import ORG_A, SITE_A, make_space


def test_invalid_space_type_rejected(session):
    """不在 6 项枚举里的 space_type 写入失败。"""
    session.add(make_space(slug="bad-type", space_type="rooftop"))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_all_six_space_types_accepted(session):
    """6 种 space_type 逐个都能写入。"""
    for i, space_type in enumerate(SPACE_TYPES):
        session.add(
            make_space(slug=f"type-{i}", space_type=space_type, summary="虚构。")
        )
    session.commit()
    assert session.query(__import__("src.space_tables.models", fromlist=["SiteSpace"]).SiteSpace).count() == 6


def test_invalid_facility_code_rejected(session):
    """不在 12 项枚举里的 facility_code 写入失败。"""
    space = make_space()
    session.add(space)
    session.commit()
    session.add(
        SiteSpaceFacility(
            org_id=ORG_A, site_id=SITE_A, space_id=space.id,
            facility_code="sauna", note=None,
        )
    )
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_all_twelve_facility_codes_accepted(session):
    """12 种 facility_code 逐个都能写入（同一空间各挂一次）。"""
    space = make_space()
    session.add(space)
    session.commit()
    for code in FACILITY_CODES:
        session.add(
            SiteSpaceFacility(
                org_id=ORG_A, site_id=SITE_A, space_id=space.id,
                facility_code=code, note=None,
            )
        )
    session.commit()
    assert session.query(SiteSpaceFacility).count() == 12


def test_summary_over_80_chars_rejected(session):
    """summary 超过 80 字写入失败；正好 80 字通过。"""
    session.add(make_space(slug="long-summary", summary="虚构" * 41))  # 82 字
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()
    ok = make_space(slug="ok-summary", summary="虚构" * 40)  # 80 字
    session.add(ok)
    session.commit()
    assert ok.id is not None
