# 字段字典：空间介绍数据表（#3041，S4-SITE-012）

任务编码：S4-SITE-012。来源：平台任务描述逐字摘录 + 样品实现对照。
三表均不设价格字段（官网不展示价格）。

## 通用字段（三表共有）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| id | UUID | 是 | 主键 |
| org_id | UUID | 是 | 组织 id |
| site_id | UUID | 是 | 空间平台站点 id |
| created_at | timestamptz | 是 | 创建时间 |
| created_by | varchar(64) | 是 | 创建人，默认 system / seed |
| updated_at | timestamptz | 是 | 更新时间 |
| deleted_at | timestamptz | 否 | 软删除时间，空表示未删除 |

## site_space（空间介绍主表）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| slug | varchar(128) | 是 | 唯一标识，如 open-desk-a |
| name | varchar(128) | 是 | 空间名称 |
| floor_label | varchar(64) | 否 | 楼层，如 3F |
| area_sqm | integer | 否 | 面积（平方米，整数） |
| capacity_min | integer | 是 | 最小容量，不得大于 capacity_max（检查约束） |
| capacity_max | integer | 是 | 最大容量 |
| space_type | varchar(32) | 是 | 枚举 6 项：open_desk / private_office / meeting_room / event_hall / lounge / podcast_studio |
| summary | varchar(256) | 否 | 简介，不超过 80 字（检查约束） |
| description | text | 否 | 富文本介绍 |
| cover_media_id | UUID | 否 | 封面媒体 id |
| sort_order | integer | 是 | 排序，默认 0 |
| status | varchar(32) | 是 | 状态，默认 draft；样品假设三态 draft / published / archived（任务未枚举取值，待核心团队确认） |

## site_space_facility（空间设施表）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| space_id | UUID | 是 | 外键 site_space.id |
| facility_code | varchar(32) | 是 | 枚举 12 项：projector / whiteboard / video_conf / phone_booth / coffee / locker / shower / accessible_toilet / printer / wifi / parking / mother_room |
| note | varchar(512) | 否 | 备注 |

唯一约束：(space_id, facility_code) 不重复。

## site_space_gallery（空间图集表）

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| space_id | UUID | 是 | 外键 site_space.id |
| media_id | UUID | 是 | 图片媒体 id |
| sort_order | integer | 是 | 排序，默认 0 |
| caption | varchar(256) | 否 | 图注 |

索引：(space_id)、(space_id, sort_order)。
