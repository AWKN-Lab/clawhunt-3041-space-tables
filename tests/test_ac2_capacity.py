"""AC2：capacity_min 大于 capacity_max 的记录写入失败（测试通过）

平台验收标准第 2 条（逐字）：
“capacity_min 大于 capacity_max 的记录写入失败（测试通过）”

检查约束 ck_space_capacity_range（capacity_min <= capacity_max）在
数据库层拦住非法行；边界 min == max 允许写入。
"""

from __future__ import annotations

import pytest
from sqlalchemy.exc import IntegrityError

from tests.conftest import make_space


def test_capacity_min_greater_than_max_rejected(session):
    """capacity_min=10、capacity_max=5 的记录写入失败。"""
    session.add(make_space(capacity_min=10, capacity_max=5))
    with pytest.raises(IntegrityError):
        session.commit()
    session.rollback()


def test_capacity_min_equal_max_allowed(session):
    """capacity_min == capacity_max 是边界合法值，写入成功。"""
    space = make_space(slug="room-equal", capacity_min=6, capacity_max=6)
    session.add(space)
    session.commit()
    assert space.id is not None


def test_capacity_min_less_than_max_allowed(session):
    """capacity_min < capacity_max 正常写入。"""
    space = make_space(slug="room-ok", capacity_min=2, capacity_max=8)
    session.add(space)
    session.commit()
    assert space.id is not None
