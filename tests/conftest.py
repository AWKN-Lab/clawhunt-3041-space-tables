"""pytest 配置：仓根进 sys.path；Alembic 与临时 SQLite 夹具。

每个测试用全新的临时 SQLite 文件：先 ``alembic upgrade head`` 建库，
再用 SQLAlchemy 会话操作；结束时关闭连接并删除文件。
"""

from __future__ import annotations

import os
import subprocess
import sys
import uuid
from datetime import datetime, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALEMBIC_INI = os.path.join(ROOT, "migrations", "alembic.ini")

# 虚构数据：固定 UUID 与时间，不含任何真实客户信息。
ORG_A = uuid.UUID("11111111-1111-4111-8111-111111111111")
SITE_A = uuid.UUID("33333333-3333-4333-8333-333333333333")
NOW = datetime(2026, 11, 27, 12, 0, 0, tzinfo=timezone.utc)


def run_alembic(*args: str, db_path: str) -> subprocess.CompletedProcess:
    """在仓根跑 alembic CLI，数据库指向临时 SQLite 文件。返回 CompletedProcess。"""
    env = dict(os.environ, ALEMBIC_SQL_URL=f"sqlite:///{db_path}")
    return subprocess.run(
        [sys.executable, "-m", "alembic", "-c", ALEMBIC_INI, *args],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )


def make_space(
    slug: str = "open-desk-a",
    name: str = "虚构共享工位区",
    capacity_min: int = 1,
    capacity_max: int = 40,
    space_type: str = "open_desk",
    summary: str | None = "虚构开放工位区。",
    status: str = "published",
):
    """一条虚构空间行（只填建表必需字段加常用字段）。"""
    from src.space_tables.models import SiteSpace

    return SiteSpace(
        org_id=ORG_A,
        site_id=SITE_A,
        slug=slug,
        name=name,
        floor_label="3F",
        area_sqm=320,
        capacity_min=capacity_min,
        capacity_max=capacity_max,
        space_type=space_type,
        summary=summary,
        description="虚构富文本介绍。",
        cover_media_id=None,
        sort_order=0,
        status=status,
        created_at=NOW,
        created_by="test",
        updated_at=NOW,
    )


@pytest.fixture()
def db_path(tmp_path):
    """全新临时 SQLite 文件路径（文件本身由 alembic 创建）。"""
    return str(tmp_path / "test-3041.db")


@pytest.fixture()
def upgraded_db(db_path):
    """upgrade head 后的数据库路径。"""
    proc = run_alembic("upgrade", "head", db_path=db_path)
    assert proc.returncode == 0, f"alembic upgrade head 失败：\n{proc.stdout}\n{proc.stderr}"
    yield db_path
    run_alembic("downgrade", "base", db_path=db_path)


@pytest.fixture()
def session(upgraded_db):
    """SQLAlchemy 会话（三张表所在库）。"""
    engine = create_engine(f"sqlite:///{upgraded_db}")
    sess = Session(engine)
    yield sess
    sess.close()
    engine.dispose()
