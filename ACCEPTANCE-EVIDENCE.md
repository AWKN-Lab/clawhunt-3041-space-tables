# 验收证据（#3041，S4-SITE-012）

任务编码：S4-SITE-012。平台验收标准逐字：

1. upgrade 与 downgrade 均成功，alembic check 无漂移
2. capacity_min 大于 capacity_max 的记录写入失败（测试通过）
3. 种子数据中 6 种 space_type 各有 1 个空间（查询结果截图或测试）

实测环境：Python 3.12.3，SQLAlchemy 2.1.9，Alembic 1.20.1，pytest 9.2.0，
临时 SQLite，未连真实数据库。实测输出原文见 `evidence/`。

## AC1：迁移往返与零漂移

- `scripts/verify_alembic.py`：ALEMBIC VERIFY: PASS（见 `evidence/alembic-20261127.log`）
- upgrade head 成功，alembic_version 为 0001；alembic check 两次均报
  `No new upgrade operations detected.`；downgrade -1 成功；二次 upgrade head 成功
- `tests/test_ac1_alembic.py`：3 项通过

## AC2：容量检查约束

- `tests/test_ac2_capacity.py`：3 项通过
- capacity_min=10、capacity_max=5 的记录写入失败（IntegrityError）；
  min == max 与 min < max 均写入成功
- 约束名：`ck_space_capacity_range`（capacity_min <= capacity_max）

## AC3：种子 6 种类型各 1 个

- `tests/test_ac3_seed.py`：3 项通过
- 种子插入 6 个空间、24 个设施行、15 张图；按 space_type 分组计数，
  6 种类型各 1 个；种子跑两遍仍为 6 个空间（幂等）
- 种子清单：`src/space_tables/seed.py`（SEED_SPACES）

## 全量测试

- pytest：19 passed in 65.18s（见 `evidence/pytest-20261127.log`）
- 构成：AC1 迁移 3 项、AC2 容量 3 项、AC3 种子 3 项、枚举 5 项、通用字段 5 项

## 变异自证

- `scripts/mutation_check.py`：MUTATION CHECK: PASS（见 `evidence/mutation-check-20261127.log`）
- A 相 19 passed in 68.54s；B 相把播客录音间的 space_type 改成 lounge 后，
  `test_seed_six_types_each_one` 变红（1 failed, 2 passed in 12.81s，
  断言 `6 种 space_type 不全`，lounge 出现 2 次、缺 podcast_studio）；
  C 相 19 passed in 62.43s；迁移文件 SHA256 变异前后一致
  5b0606e8d59b4d4b6bde4da77d28583e1920cfb94111868057300f9fa62b1c00

## 一键复跑

- `bash setup.sh`：SELFTEST: PASS（见 `evidence/selftest-setup-sh-20261127.log`）
- MANIFEST：`sha256sum -c MANIFEST` 全 OK（文件数见 MANIFEST）

## 未执行（诚实记录）

- PostgreSQL 16 实测、真实库迁移、官网前端展示对接：须中标后在集成环境里补，
  本样品只在临时 SQLite 上验证。
- status 取值任务未枚举；样品假设 draft / published / archived 三态，
  待核心团队确认。
