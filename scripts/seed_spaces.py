#!/usr/bin/env python3
"""种子脚本：建库（alembic upgrade head）后写入 6 个虚构空间。

用法：
    python scripts/seed_spaces.py [db_path]

- db_path 省略时用环境变量 ALEMBIC_SQL_URL，否则默认 ./spaces.db。
- 先跑 alembic upgrade head，再调 src.space_tables.seed.seed()。
- 种子幂等：重复跑不重复插入。结束打印各表行数与 6 种 space_type 的计数。
- 只写本地 SQLite 文件，不连真实数据库；种子数据全部虚构。
"""

from __future__ import annotations

import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sqlalchemy import create_engine, func  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from src.space_tables.models import SiteSpace  # noqa: E402
from src.space_tables.seed import seed  # noqa: E402


def main() -> int:
    db_path = sys.argv[1] if len(sys.argv) > 1 else "spaces.db"
    url = os.environ.get("ALEMBIC_SQL_URL") or f"sqlite:///{db_path}"
    env = dict(os.environ, ALEMBIC_SQL_URL=url)
    proc = subprocess.run(
        [sys.executable, "-m", "alembic", "-c",
         os.path.join(ROOT, "migrations", "alembic.ini"), "upgrade", "head"],
        cwd=ROOT,
        env=env,
    )
    if proc.returncode != 0:
        print("FAIL: alembic upgrade head")
        return 1
    engine = create_engine(url)
    with Session(engine) as session:
        inserted = seed(session)
        counts = dict(
            session.query(SiteSpace.space_type, func.count())
            .group_by(SiteSpace.space_type)
            .all()
        )
    print(f"seeded: {inserted}")
    print(f"space_type counts: {counts}")
    print(f"total spaces: {sum(counts.values())}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
