# 阶段 0 pilot：OpenAlex 单库

生成时间：2026-11-25T12:03:11+00:00

本阶段只验证查询、游标接口、字段可得性、摘要重建与去重协议，不是 PRISMA 完整检索。

| Search ID | Theme | Window | meta.count | 行数 | HTTP | 访问时间（UTC） |
|---|---|---:|---:|---:|---:|---|
| P-T4-OA-2015-2026 | T4 | 2015-2026 | 1086 | 200 | 200 | 2026-11-25T12:01:44+00:00 |
| P-T4-OA-2024-2026 | T4 | 2024-2026 | 724 | 200 | 200 | 2026-11-25T12:01:50+00:00 |
| P-T6-OA-2015-2026 | T6 | 2015-2026 |  | 0 | error | 2026-11-25T12:01:56+00:00 |
| P-T6-OA-2024-2026 | T6 | 2024-2026 |  | 0 | error | 2026-11-25T12:02:53+00:00 |

## 计数解释

`meta.count` 是访问时的快照命中数；`records_written` 是本次 pilot 第一个 cursor 响应实际落盘的行数。二者的差额不是缺失，而是 pilot 未遍历后续 cursor；阶段 1 全量检索必须遍历至 `next_cursor` 为空，并以实际去重前记录行数作为 PRISMA 计数。

## 字段与去重

字段统计见 `pilot_field_audit.csv`；逐条键见 `pilot_dedup_keys.csv`。去重优先级为 DOI、去版本号的 arXiv ID、无年份规范化标题；同标题不同年份的碰撞只进入 `dedup_review_queue.csv`，不自动合并。

## 摘要

OpenAlex `abstract_inverted_index` 已按位置重建；已知记录 `10.3390/app9245269` 与 Crossref 独立返回摘要逐字一致，测试见 `test_openalex_audit.py` 与 `validation/`。无摘要记录不得静默丢弃，筛选时须使用 Crossref/arXiv 补摘要，或记 `screen_basis=title_only`；无法判断时排除原因记 `no_abstract_title_uninformative`。

## 查询适配

OpenAlex 拒绝引号短语内部通配符，已显式展开单复数与词干变体；原始式和执行式均在 `search_log.csv`。本 pilot 使用 `cursor=*`、`sort=publication_date:desc`、`per-page=200`，未使用 page 参数。

## Go/No-Go

未判定。全文筛选完成前不得应用任何主题阈值。

## 未核验项

- P-T6-OA-2015-2026: HTTP 429: {"error":"Rate limit exceeded","message":"Anonymous search is temporarily rate-limited while the search cluster is under elevated load. Please retry in 31s, or use a free API key for uninterrupted access: https://openalex.org/rest-api.","retryAfter":31}
- P-T6-OA-2024-2026: HTTP 429: {"error":"Rate limit exceeded","message":"Anonymous search is temporarily rate-limited while the search cluster is under elevated load. Please retry in 39s, or use a free API key for uninterrupted access: https://openalex.org/rest-api.","retryAfter":39}
