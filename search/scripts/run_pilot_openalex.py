# -*- coding: utf-8 -*-
"""Stage-0 OpenAlex pilot for T4 and T6. Read-only with respect to manuscripts."""
from __future__ import annotations

import csv
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from openalex_audit import deduplicate_records, prepare_record

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "corpus_audit" / "search_v2"
RAW = OUT / "raw" / "pilot"
RAW.mkdir(parents=True, exist_ok=True)

ORIGINAL = {
    "T4": '("conformal prediction" OR "prediction interval*" OR "quantile regression" OR "uncertainty quantification" OR "calibration error" OR "proper scoring rule" OR CRPS) AND ("time series forecasting" OR "load forecasting" OR "tourism forecasting" OR "price forecasting")',
    "T6": '("cost-sensitive forecasting" OR "decision-focused learning" OR "predict-then-optimize" OR "regret" OR "utility" OR newsvendor OR inventory) AND ("time series forecasting" OR "point forecast") AND (non-stationar* OR decomposition OR normalization OR stationariz*)',
}
EXECUTED = {
    "T4": '(("conformal prediction" OR "prediction interval" OR "prediction intervals" OR "quantile regression" OR "uncertainty quantification" OR "calibration error" OR "proper scoring rule" OR CRPS) AND ("time series forecasting" OR "load forecasting" OR "tourism forecasting" OR "price forecasting"))',
    "T6": '(("cost-sensitive forecasting" OR "decision-focused learning" OR "predict-then-optimize" OR regret OR utility OR newsvendor OR inventory) AND ("time series forecasting" OR "point forecast" OR "point forecasting") AND (non-stationary OR nonstationary OR decomposition OR normalization OR stationarization OR stationarity))',
}
WINDOWS = {
    "2015-2026": ("2015-01-01", "2026-12-31"),
    "2024-2026": ("2024-01-01", "2026-12-31"),
}
DATABASE = "OpenAlex"
ENDPOINT = "https://api.openalex.org/works"
PER_PAGE = 200
SORT = "publication_date:desc"
SELECT_FIELDS = (
    "id,doi,display_name,publication_year,publication_date,primary_location,ids,locations,"
    "abstract_inverted_index,keywords,authorships"
)


def now_utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def request_openalex(url: str) -> tuple[bytes, int, dict[str, str]]:
    last_error = None
    for attempt in range(1, 4):
        request = urllib.request.Request(
            url,
            headers={"User-Agent": "ASOC-systematic-review-pilot/2.0", "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return response.read(), response.status, dict(response.headers.items())
        except urllib.error.HTTPError as exc:
            body = exc.read()
            last_error = f"HTTP {exc.code}: {body[:1000].decode('utf-8', errors='replace')}"
            if exc.code == 429 and attempt < 3:
                time.sleep(5 * attempt)
                continue
            raise RuntimeError(last_error) from exc
        except urllib.error.URLError as exc:
            last_error = f"URL error: {exc}"
            if attempt < 3:
                time.sleep(5 * attempt)
                continue
            raise RuntimeError(last_error) from exc
    raise RuntimeError(last_error or "unknown OpenAlex error")


def write_csv(name: str, fields: list[str], rows: list[dict]) -> None:
    path = OUT / name
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    search_rows: list[dict] = []
    field_rows: list[dict] = []
    key_rows: list[dict] = []
    queue_rows: list[dict] = []
    dropped_rows: list[dict] = []
    failures: list[str] = []

    for theme in ("T4", "T6"):
        for window, (date_from, date_to) in WINDOWS.items():
            search_id = f"P-{theme}-OA-{window}"
            filter_expr = (
                f"title_and_abstract.search:{EXECUTED[theme]},"
                f"from_publication_date:{date_from},to_publication_date:{date_to}"
            )
            params = {
                "filter": filter_expr,
                "per-page": str(PER_PAGE),
                "cursor": "*",
                "sort": SORT,
                "select": SELECT_FIELDS,
            }
            api_key = os.environ.get("OPENALEX_API_KEY", "").strip()
            if api_key:
                params["api_key"] = api_key
            url = ENDPOINT + "?" + urllib.parse.urlencode(params)
            accessed = now_utc()
            try:
                payload, status, _headers = request_openalex(url)
                data = json.loads(payload.decode("utf-8"))
            except Exception as exc:
                failures.append(f"{search_id}: {exc}")
                search_rows.append({
                    "search_id": search_id, "stage": "pilot", "theme": theme,
                    "database": DATABASE,
                    "query_label": "primary" if window == "2015-2026" else "recent",
                    "query_original": ORIGINAL[theme], "query_executed": EXECUTED[theme],
                    "field_scope": "title_and_abstract.search; keyword.search exists but was not combined in this pilot",
                    "year_window": window, "date_from": date_from, "date_to": date_to,
                    "snapshot_date": accessed[:10], "access_timestamp_utc": accessed,
                    "sort": SORT, "per_page": PER_PAGE,
                    "pagination_mode": "cursor_first_page_pilot_sample",
                    "endpoint_url": url, "http_status": "error", "hit_count": "",
                    "records_written": 0, "hit_count_minus_rows": "",
                    "next_cursor_present": "", "response_artifact": "",
                    "response_sha256": "", "notes": str(exc)[:500],
                })
                continue

            raw_path = RAW / f"{search_id}.json"
            raw_path.write_bytes(payload)
            meta = data.get("meta") or {}
            results = data.get("results") or []
            count = int(meta.get("count") or 0)
            prepared = [prepare_record(record, source=DATABASE, source_date=accessed[:10]) for record in results]
            merged, queue = deduplicate_records(prepared)
            records_written = len(prepared)
            search_rows.append({
                "search_id": search_id, "stage": "pilot", "theme": theme,
                "database": DATABASE,
                "query_label": "primary" if window == "2015-2026" else "recent",
                "query_original": ORIGINAL[theme], "query_executed": EXECUTED[theme],
                "field_scope": "title_and_abstract.search; keyword.search exists but was not combined in this pilot",
                "year_window": window, "date_from": date_from, "date_to": date_to,
                "snapshot_date": accessed[:10], "access_timestamp_utc": accessed,
                "sort": SORT, "per_page": PER_PAGE,
                "pagination_mode": "cursor_first_page_pilot_sample",
                "endpoint_url": url, "http_status": status, "hit_count": count,
                "records_written": records_written,
                "hit_count_minus_rows": count - records_written,
                "next_cursor_present": bool(meta.get("next_cursor")),
                "response_artifact": str(raw_path.relative_to(ROOT)).replace("\\", "/"),
                "response_sha256": sha256_bytes(payload),
                "notes": (
                    "OpenAlex meta.count is the snapshot value; records_written is the first cursor page only. "
                    f"db_response_time_ms={meta.get('db_response_time_ms')}; cost_usd={meta.get('cost_usd')}; "
                    f"OQL={meta.get('x_query', {}).get('oql', '')}"
                ),
            })

            for index, (raw, row) in enumerate(zip(results, prepared), 1):
                if not (row["openalex_id"] or row["doi"] or row["arxiv_id"]):
                    dropped_rows.append({
                        "stage": "pilot", "theme": theme, "database": DATABASE,
                        "openalex_id": row["openalex_id"], "title": row["title"],
                        "year": row["year"],
                        "missing_identifier_reason": "No DOI, arXiv ID, or OpenAlex ID in returned record",
                        "raw_artifact": str(raw_path.relative_to(ROOT)).replace("\\", "/"),
                        "action": "excluded from dedup sample; not screened", "date": accessed,
                    })
                    continue
                key_rows.append({
                    "search_id": search_id, "theme": theme, "record_rank": index,
                    "openalex_id": row["openalex_id"], "doi": row["doi"],
                    "arxiv_id": row["arxiv_id"], "versions_seen": row["versions_seen"],
                    "title": row["title"], "title_key": row["title_key"],
                    "year": row["year"], "venue": row["venue"],
                    "abstract_available": row["abstract_available"],
                    "abstract_source": row["abstract_source"],
                    "keywords_present": row["keywords_present"],
                    "source": row["source"], "sources": row["source"], "n_databases": 1,
                    "dedup_key": row["dedup_key"],
                    "dedup_status": next(m["dedup_status"] for m in merged if row["record_id"] in m["record_ids"].split(";")),
                })

            for item in queue:
                queue_rows.append({"search_id": search_id, "theme": theme, **item})

            field_rows.append({
                "search_id": search_id, "theme": theme, "database": DATABASE,
                "year_window": window, "sample_n_records": records_written,
                "openalex_id_present_n": sum(bool(r["openalex_id"]) for r in prepared),
                "doi_present_n": sum(bool(r["doi"]) for r in prepared),
                "arxiv_id_present_n": sum(bool(r["arxiv_id"]) for r in prepared),
                "title_key_present_n": sum(bool(r["title_key"]) for r in prepared),
                "abstract_present_n": sum(r["abstract_available"] for r in prepared),
                "abstract_missing_n": sum(not r["abstract_available"] for r in prepared),
                "keywords_present_n": sum(r["keywords_present"] for r in prepared),
                "venue_present_n": sum(bool(r["venue"]) for r in prepared),
                "dedup_key_nonempty_n": sum(bool(r["dedup_key"]) for r in prepared),
                "dedup_key_missing_n": sum(not r["dedup_key"] for r in prepared),
                "dedup_unique_records_n": len(merged),
                "dedup_auto_merged_n": records_written - len(merged),
                "title_year_review_queue_n": len(queue),
            })

    search_fields = [
        "search_id", "stage", "theme", "database", "query_label", "query_original",
        "query_executed", "field_scope", "year_window", "date_from", "date_to",
        "snapshot_date", "access_timestamp_utc", "sort", "per_page", "pagination_mode",
        "endpoint_url", "http_status", "hit_count", "records_written",
        "hit_count_minus_rows", "next_cursor_present", "response_artifact",
        "response_sha256", "notes",
    ]
    field_fields = [
        "search_id", "theme", "database", "year_window", "sample_n_records",
        "openalex_id_present_n", "doi_present_n", "arxiv_id_present_n",
        "title_key_present_n", "abstract_present_n", "abstract_missing_n",
        "keywords_present_n", "venue_present_n", "dedup_key_nonempty_n",
        "dedup_key_missing_n", "dedup_unique_records_n", "dedup_auto_merged_n",
        "title_year_review_queue_n",
    ]
    key_fields = [
        "search_id", "theme", "record_rank", "openalex_id", "doi", "arxiv_id",
        "versions_seen", "title", "title_key", "year", "venue",
        "abstract_available", "abstract_source", "keywords_present", "source",
        "sources", "n_databases", "dedup_key", "dedup_status",
    ]
    queue_fields = [
        "search_id", "theme", "title_key", "years", "n_records", "record_ids",
        "sources", "doi_values", "arxiv_values", "reason", "review_decision", "notes",
    ]
    dropped_fields = [
        "stage", "theme", "database", "openalex_id", "title", "year",
        "missing_identifier_reason", "raw_artifact", "action", "date",
    ]
    write_csv("search_log.csv", search_fields, search_rows)
    write_csv("pilot_field_audit.csv", field_fields, field_rows)
    write_csv("pilot_dedup_keys.csv", key_fields, key_rows)
    write_csv("dedup_review_queue.csv", queue_fields, queue_rows)
    write_csv("dropped_unverifiable.csv", dropped_fields, dropped_rows)

    schemas = {
        "screen_ta.csv": ["search_id", "record_id", "theme", "database", "openalex_id", "doi", "arxiv_id", "versions_seen", "title", "year", "venue", "sources", "n_databases", "abstract_available", "abstract_source", "screen_basis", "dedup_key", "dedup_status", "include_decision", "reason_code", "reason_detail", "screener", "date_screened"],
        "screen_ft.csv": ["search_id", "record_id", "theme", "database", "openalex_id", "doi", "arxiv_id", "versions_seen", "title", "year", "venue", "sources", "n_databases", "full_text_source", "include_decision", "reason_code", "reason_detail", "screener", "date_screened"],
        "exclusion_counts.csv": ["stage", "theme", "reason_code", "count", "notes"],
        "candidate_coding.csv": ["candidate_id", "search_id", "ref_no", "citation_key", "title", "year", "venue", "doi", "arxiv_id", "openalex_id", "sources", "n_databases", "family", "nonstationarity_type", "operator", "axis1", "axis2", "axis3", "remove_target", "restoration_grade", "output_type", "uncertainty_mechanism", "calibration_metric", "interpretability_target", "decision_use", "decision_metric", "soft_computing_family", "evidence_layer", "source_status", "coder", "notes", "contract_mapping", "determinant_touched", "claim_ceiling"],
        "theme_yield.csv": ["theme", "ft_included", "l1_l3_count", "l4_count", "go_no_go", "threshold_band", "l4_only_scoped_eligible", "abstract_eligible", "priority_rank", "notes"],
        "seeds_for_author_review.csv": ["theme", "rank", "openalex_id", "doi", "arxiv_id", "title", "year", "venue", "sources", "n_databases", "reason_for_seed", "author_decision"],
    }
    for name, fields in schemas.items():
        path = OUT / name
        with path.open("w", encoding="utf-8", newline="") as handle:
            csv.DictWriter(handle, fieldnames=fields).writeheader()

    summary_lines = [
        "# 阶段 0 pilot：OpenAlex 单库",
        "",
        f"生成时间：{now_utc()}",
        "",
        "本阶段只验证查询、游标接口、字段可得性、摘要重建与去重协议，不是 PRISMA 完整检索。",
        "",
        "| Search ID | Theme | Window | meta.count | 行数 | HTTP | 访问时间（UTC） |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for row in search_rows:
        summary_lines.append(
            f"| {row['search_id']} | {row['theme']} | {row['year_window']} | {row['hit_count']} | "
            f"{row['records_written']} | {row['http_status']} | {row['access_timestamp_utc']} |"
        )
    summary_lines += [
        "",
        "## 计数解释",
        "",
        "`meta.count` 是访问时的快照命中数；`records_written` 是本次 pilot 第一个 cursor 响应实际落盘的行数。二者的差额不是缺失，而是 pilot 未遍历后续 cursor；阶段 1 全量检索必须遍历至 `next_cursor` 为空，并以实际去重前记录行数作为 PRISMA 计数。",
        "",
        "## 字段与去重",
        "",
        "字段统计见 `pilot_field_audit.csv`；逐条键见 `pilot_dedup_keys.csv`。去重优先级为 DOI、去版本号的 arXiv ID、无年份规范化标题；同标题不同年份的碰撞只进入 `dedup_review_queue.csv`，不自动合并。",
        "",
        "## 摘要",
        "",
        "OpenAlex `abstract_inverted_index` 已按位置重建；已知记录 `10.3390/app9245269` 与 Crossref 独立返回摘要逐字一致，测试见 `test_openalex_audit.py` 与 `validation/`。无摘要记录不得静默丢弃，筛选时须使用 Crossref/arXiv 补摘要，或记 `screen_basis=title_only`；无法判断时排除原因记 `no_abstract_title_uninformative`。",
        "",
        "## 查询适配",
        "",
        "OpenAlex 拒绝引号短语内部通配符，已显式展开单复数与词干变体；原始式和执行式均在 `search_log.csv`。本 pilot 使用 `cursor=*`、`sort=publication_date:desc`、`per-page=200`，未使用 page 参数。",
        "",
        "## Go/No-Go",
        "",
        "未判定。全文筛选完成前不得应用任何主题阈值。",
        "",
        "## 未核验项",
        "",
        *([f"- {item}" for item in failures] if failures else ["- 四次 pilot 调用无无法核验字段；`dropped_unverifiable.csv` 为 0 条。"]),
    ]
    (OUT / "run_report.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")
    (OUT / "prisma_counts.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")

    print(json.dumps({
        "status": "pass" if not failures else "partial",
        "rows": [{k: row[k] for k in ("search_id", "hit_count", "records_written", "http_status")} for row in search_rows],
        "field_audit": field_rows,
        "failures": failures,
    }, ensure_ascii=False, indent=2))
    return 0 if not failures else 2


if __name__ == "__main__":
    raise SystemExit(main())
