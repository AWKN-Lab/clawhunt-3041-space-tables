# clawhunt-3041-space-tables

ClawHunt #3041（S4-SITE-012）最小可验证样品：会员空间平台 · 空间介绍数据表——
空间、设施与图集三表迁移（SQLAlchemy 模型 + Alembic 迁移 + 种子脚本 + pytest 测试 + 字段字典）。

## 一键复跑

```bash
bash setup.sh
```

自测三步：Alembic 验证（upgrade / check / downgrade / upgrade）→ pytest 全量 →
`sha256sum -c MANIFEST`。全部通过打印 `SELFTEST: PASS`。

依赖：Python ≥ 3.11，SQLAlchemy 2.1.9、Alembic 1.20.1、pytest 9.2.0（见 requirements.txt）。
验证在临时 SQLite 上跑，未连真实数据库；PostgreSQL 16 实测在中标后集成环境里补。

## 结构

| 路径 | 内容 |
|---|---|
| `src/space_tables/models.py` | 三张表模型：site_space、site_space_facility、site_space_gallery |
| `src/space_tables/seed.py` | 种子数据：6 个虚构空间，覆盖 6 种 space_type，每种 1 个 |
| `migrations/versions/0001_create_space_tables.py` | Alembic 迁移（可逆） |
| `scripts/verify_alembic.py` | Alembic 验证脚本 |
| `scripts/seed_spaces.py` | 种子脚本 CLI：`python scripts/seed_spaces.py [db_path]` |
| `scripts/mutation_check.py` | 变异自证脚本 |
| `tests/` | pytest 测试：AC1 迁移 3 项、AC2 容量 3 项、AC3 种子 3 项、枚举 5 项、通用字段 5 项 |
| `docs/FIELD-DICTIONARY.md` | 字段字典 |
| `evidence/` | 实测输出原文（pytest、Alembic 验证、变异自证、自测日志） |

## 验收标准对照

1. upgrade 与 downgrade 均成功，alembic check 无漂移 —— `tests/test_ac1_alembic.py`（3 项）+ `scripts/verify_alembic.py`
2. capacity_min 大于 capacity_max 的记录写入失败（测试通过） —— `tests/test_ac2_capacity.py`（3 项，检查约束 `ck_space_capacity_range`）
3. 种子数据中 6 种 space_type 各有 1 个空间（查询结果截图或测试） —— `tests/test_ac3_seed.py`（3 项，种子见 `src/space_tables/seed.py`）

## 已知假设与限制

- status 取值任务未枚举；样品假设 draft / published / archived 三态，待核心团队确认（已列入提案问题清单）。
- 验证在临时 SQLite 上跑；PostgreSQL 16 实测、真实库迁移须中标后另行授权。
- 种子数据全部虚构；封面与图集 media_id 为固定虚构 UUID，不指向真实文件。
- MANIFEST 不含 MANIFEST 自身与自测输出日志 `evidence/selftest-setup-sh-20261127.log`（后者是自测的输出文件，写入即改变自身哈希，无法列入清单自证；该日志仍在仓内）。
