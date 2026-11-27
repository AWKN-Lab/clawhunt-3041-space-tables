"""种子数据：6 个虚构空间，覆盖 6 种 space_type，每种恰好 1 个。

任务编码：S4-SITE-012。对应平台验收标准第 3 条（逐字）：
“种子数据中 6 种 space_type 各有 1 个空间（查询结果截图或测试）”

空间名、楼层、面积、容量、简介全部虚构，不出现任何真实客户名称、
真实企业信息与真实个人信息。媒体 id 均为固定虚构 UUID（不指向真实文件）。

种子是幂等的：按 slug 查重，已存在则跳过，不重复插入。
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from src.space_tables.models import SiteSpace, SiteSpaceFacility, SiteSpaceGallery

ORG_ID = uuid.UUID("11111111-1111-4111-8111-111111111111")
SITE_ID = uuid.UUID("33333333-3333-4333-8333-333333333333")
NOW = datetime(2026, 11, 27, 12, 0, 0, tzinfo=timezone.utc)

#: 6 个虚构空间：slug、名称、楼层、面积（平方米，整数）、最小/最大容量、
#: 类型、80 字内简介、设施编码、图集张数。
SEED_SPACES = [
    {
        "slug": "open-desk-a",
        "name": "虚构共享工位区",
        "floor_label": "3F",
        "area_sqm": 320,
        "capacity_min": 1,
        "capacity_max": 40,
        "space_type": "open_desk",
        "summary": "虚构开放工位区，采光好，适合临时办公与交流。",
        "facilities": ["wifi", "coffee", "printer", "locker"],
        "gallery_count": 3,
    },
    {
        "slug": "private-office-b",
        "name": "虚构独立办公室",
        "floor_label": "5F",
        "area_sqm": 48,
        "capacity_min": 2,
        "capacity_max": 8,
        "space_type": "private_office",
        "summary": "虚构独立办公室，可上锁，适合小团队长期入驻。",
        "facilities": ["wifi", "whiteboard", "locker", "phone_booth"],
        "gallery_count": 2,
    },
    {
        "slug": "meeting-room-c",
        "name": "虚构会议室",
        "floor_label": "4F",
        "area_sqm": 36,
        "capacity_min": 4,
        "capacity_max": 12,
        "space_type": "meeting_room",
        "summary": "虚构会议室，配投影与视频会议，适合例会与评审。",
        "facilities": ["projector", "whiteboard", "video_conf", "wifi"],
        "gallery_count": 2,
    },
    {
        "slug": "event-hall-d",
        "name": "虚构活动大厅",
        "floor_label": "1F",
        "area_sqm": 480,
        "capacity_min": 20,
        "capacity_max": 120,
        "space_type": "event_hall",
        "summary": "虚构活动大厅，层高足，适合发布会与路演活动。",
        "facilities": ["projector", "video_conf", "coffee", "accessible_toilet", "parking"],
        "gallery_count": 4,
    },
    {
        "slug": "lounge-e",
        "name": "虚构休闲 lounge",
        "floor_label": "6F",
        "area_sqm": 90,
        "capacity_min": 1,
        "capacity_max": 20,
        "space_type": "lounge",
        "summary": "虚构休闲区，沙发与咖啡，适合放松与非正式洽谈。",
        "facilities": ["coffee", "wifi", "mother_room", "shower"],
        "gallery_count": 2,
    },
    {
        "slug": "podcast-studio-f",
        "name": "虚构播客录音间",
        "floor_label": "2F",
        "area_sqm": 24,
        "capacity_min": 1,
        "capacity_max": 4,
        "space_type": "podcast_studio",
        "summary": "虚构播客录音间，隔音处理，适合录制节目与访谈。",
        "facilities": ["phone_booth", "wifi", "locker"],
        "gallery_count": 2,
    },
]


def seed(session: Session) -> dict[str, int]:
    """插入 6 个虚构空间及其设施与图集，返回各表插入行数。"""
    spaces = facilities = gallery = 0
    for order, item in enumerate(SEED_SPACES):
        existing = (
            session.query(SiteSpace).filter_by(slug=item["slug"]).one_or_none()
        )
        if existing is not None:
            continue
        space = SiteSpace(
            org_id=ORG_ID,
            site_id=SITE_ID,
            slug=item["slug"],
            name=item["name"],
            floor_label=item["floor_label"],
            area_sqm=item["area_sqm"],
            capacity_min=item["capacity_min"],
            capacity_max=item["capacity_max"],
            space_type=item["space_type"],
            summary=item["summary"],
            description=f"{item['name']}的富文本介绍（虚构占位文字）。",
            cover_media_id=uuid.uuid5(uuid.NAMESPACE_URL, f"cover-{item['slug']}"),
            sort_order=order,
            status="published",
            created_at=NOW,
            created_by="seed",
            updated_at=NOW,
        )
        session.add(space)
        session.flush()
        spaces += 1
        for code in item["facilities"]:
            session.add(
                SiteSpaceFacility(
                    org_id=ORG_ID,
                    site_id=SITE_ID,
                    space_id=space.id,
                    facility_code=code,
                    note=None,
                    created_at=NOW,
                    created_by="seed",
                    updated_at=NOW,
                )
            )
            facilities += 1
        for idx in range(item["gallery_count"]):
            session.add(
                SiteSpaceGallery(
                    org_id=ORG_ID,
                    site_id=SITE_ID,
                    space_id=space.id,
                    media_id=uuid.uuid5(
                        uuid.NAMESPACE_URL, f"gallery-{item['slug']}-{idx}"
                    ),
                    sort_order=idx,
                    caption=f"{item['name']}图 {idx + 1}（虚构）",
                    created_at=NOW,
                    created_by="seed",
                    updated_at=NOW,
                )
            )
            gallery += 1
    session.commit()
    return {"spaces": spaces, "facilities": facilities, "gallery": gallery}
