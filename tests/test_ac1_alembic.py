"""AC1：upgrade 与 downgrade 均成功，alembic check 无漂移

平台验收标准第 1 条（逐字）：
“upgrade 与 downgrade 均成功，alembic check 无漂移”
"""

from __future__ import annotations

from sqlalchemy import inspect

from tests.conftest import run_alembic


def test_upgrade_creates_three_tables(session, upgraded_db):
    """upgrade head 后三张表都在。"""
    engine = session.get_bind()
    tables = set(inspect(engine).get_table_names())
    assert {"site_space", "site_space_facility", "site_space_gallery"} <= tables


def test_alembic_check_no_drift(db_path):
    """upgrade 后 alembic check 报零漂移（模型与迁移 DDL 真比对）。"""
    proc = run_alembic("upgrade", "head", db_path=db_path)
    assert proc.returncode == 0
    proc = run_alembic("check", db_path=db_path)
    assert proc.returncode == 0, f"alembic check 失败：\n{proc.stdout}\n{proc.stderr}"
    assert "No new upgrade operations detected." in proc.stdout


def test_downgrade_drops_three_tables(db_path):
    """downgrade -1 后三张表消失，再 upgrade head 能回来（迁移可逆）。"""
    proc = run_alembic("upgrade", "head", db_path=db_path)
    assert proc.returncode == 0
    proc = run_alembic("downgrade", "-1", db_path=db_path)
    assert proc.returncode == 0, f"downgrade -1 失败：\n{proc.stdout}\n{proc.stderr}"
    from sqlalchemy import create_engine
    from sqlalchemy import inspect as sa_inspect

    engine = create_engine(f"sqlite:///{db_path}")
    tables = set(sa_inspect(engine).get_table_names())
    engine.dispose()
    assert not (
        {"site_space", "site_space_facility", "site_space_gallery"} & tables
    ), f"downgrade 后仍有表残留：{tables}"
    proc = run_alembic("upgrade", "head", db_path=db_path)
    assert proc.returncode == 0, "二次 upgrade head 失败，迁移不可逆"
    proc = run_alembic("check", db_path=db_path)
    assert proc.returncode == 0
    assert "No new upgrade operations detected." in proc.stdout
