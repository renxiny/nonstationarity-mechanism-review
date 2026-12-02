# -*- coding: utf-8 -*-
"""Auditable OpenAlex normalization, abstract reconstruction and deduplication helpers."""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from typing import Any, Iterable

ARXIV_DOI_RE = re.compile(r"10\.48550/arxiv\.([^/?#\s]+)", re.I)
ARXIV_URL_RE = re.compile(r"arxiv\.org/(?:abs|pdf)/([^?#\s]+)", re.I)
VERSION_RE = re.compile(r"v(\d+)$", re.I)


def normalize_doi(value: str | None) -> str:
    """Lowercase a DOI and remove URL or doi: wrappers."""
    text = (value or "").strip().lower()
    text = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", text)
    text = re.sub(r"^doi:\s*", "", text)
    return text.strip()


def normalize_arxiv_id(value: str | None) -> tuple[str, str]:
    """Return (versionless arXiv ID, version suffix without the leading v)."""
    text = (value or "").strip().lower()
    match = ARXIV_DOI_RE.search(text) or ARXIV_URL_RE.search(text)
    if not match:
        match = re.search(r"(?:^|arxiv:)([a-z-]+/\d{7}|\d{4}\.\d{4,5})(v\d+)?$", text)
        if not match:
            return "", ""
        identifier = match.group(1)
        version = (match.group(2) or "")[1:]
        return identifier, version
    identifier = match.group(1).rstrip("/")
    if identifier.lower().endswith(".pdf"):
        identifier = identifier[:-4]
    version_match = VERSION_RE.search(identifier)
    if version_match:
        return identifier[: version_match.start()].lower(), version_match.group(1)
    return identifier.lower(), ""


def collect_arxiv_versions(record: dict[str, Any]) -> tuple[str, list[str]]:
    """Collect all arXiv identifiers and versions visible on an OpenAlex record."""
    candidates: list[str] = []
    for key, value in (record.get("ids") or {}).items():
        if value and (key and "arxiv" in key.lower()):
            candidates.append(str(value))
    for location in record.get("locations") or []:
        for key in ("landing_page_url", "pdf_url"):
            if location.get(key):
                candidates.append(str(location[key]))
    canonical_ids: list[str] = []
    seen: set[str] = set()
    for candidate in candidates:
        canonical, version = normalize_arxiv_id(candidate)
        if not canonical:
            continue
        canonical_ids.append(canonical)
        seen.add(f"arxiv:{canonical}{'v' + version if version else ''}")
    canonical = sorted(canonical_ids)[0] if canonical_ids else ""
    return canonical, sorted(seen)


def normalize_title(value: str | None) -> str:
    """Lowercase, treat hyphens/punctuation as spaces, collapse whitespace; year is excluded."""
    text = unicodedata.normalize("NFKC", value or "").casefold()
    for hyphen in ("-", "\u2010", "\u2011", "\u2012", "\u2013", "\u2014"):
        text = text.replace(hyphen, " ")
    text = "".join(ch if ch.isalnum() or ch.isspace() else " " for ch in text)
    return re.sub(r"\s+", " ", text).strip()


def reconstruct_abstract(inverted_index: dict[str, list[int]] | None) -> str:
    """Rebuild abstract text by token position; reject gaps or conflicting tokens."""
    if not inverted_index:
        return ""
    positions: dict[int, str] = {}
    max_position = -1
    for token, token_positions in inverted_index.items():
        for raw_position in token_positions or []:
            if not isinstance(raw_position, int) or raw_position < 0:
                raise ValueError(f"Invalid abstract position for token {token!r}: {raw_position!r}")
            previous = positions.get(raw_position)
            if previous is not None and previous != token:
                raise ValueError(f"Conflicting abstract tokens at position {raw_position}: {previous!r}, {token!r}")
            positions[raw_position] = token
            max_position = max(max_position, raw_position)
    missing = [position for position in range(max_position + 1) if position not in positions]
    if missing:
        raise ValueError(f"Abstract inverted index has {len(missing)} missing positions; first={missing[0]}")
    return " ".join(positions[position] for position in range(max_position + 1))


def build_dedup_key(doi: str, arxiv_id: str, title: str) -> str:
    """Priority key: DOI, versionless arXiv ID, normalized title without year."""
    if doi:
        return f"doi:{doi}"
    if arxiv_id:
        return f"arxiv:{arxiv_id}"
    title_key = normalize_title(title)
    return f"title:{title_key}" if title_key else ""


def prepare_record(record: dict[str, Any], *, source: str, source_date: str) -> dict[str, Any]:
    """Map one raw OpenAlex work to the audit record shape."""
    doi = normalize_doi(record.get("doi"))
    arxiv_id, versions = collect_arxiv_versions(record)
    title = record.get("display_name") or record.get("title") or ""
    abstract = reconstruct_abstract(record.get("abstract_inverted_index"))
    openalex_id = record.get("id") or ""
    return {
        "record_id": openalex_id or f"{source}:{doi or arxiv_id or normalize_title(title)}",
        "openalex_id": openalex_id,
        "doi": doi,
        "arxiv_id": arxiv_id,
        "versions_seen": ";".join(versions),
        "title": title,
        "title_key": normalize_title(title),
        "year": str(record.get("publication_year") or ""),
        "venue": (((record.get("primary_location") or {}).get("source") or {}).get("display_name") or ""),
        "abstract": abstract,
        "abstract_source": "openalex_reconstructed" if abstract else "",
        "abstract_available": bool(abstract),
        "keywords_present": bool(record.get("keywords")),
        "source": source,
        "source_date": source_date,
        "dedup_key": build_dedup_key(doi, arxiv_id, title),
    }


class _UnionFind:
    def __init__(self, size: int) -> None:
        self.parent = list(range(size))

    def find(self, item: int) -> int:
        while self.parent[item] != item:
            self.parent[item] = self.parent[self.parent[item]]
            item = self.parent[item]
        return item

    def union(self, left: int, right: int) -> None:
        left_root, right_root = self.find(left), self.find(right)
        if left_root != right_root:
            self.parent[right_root] = left_root


def _group_indices(records: list[dict[str, Any]], field: str) -> Iterable[list[int]]:
    groups: dict[str, list[int]] = defaultdict(list)
    for index, record in enumerate(records):
        if record.get(field):
            groups[str(record[field])].append(index)
    yield from groups.values()


def deduplicate_records(records: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Apply DOI, arXiv, then same-title-same-year matching; queue cross-year title collisions."""
    if not records:
        return [], []
    union_find = _UnionFind(len(records))
    rows = [dict(record) for record in records]

    for group in _group_indices(rows, "doi"):
        for index in group[1:]:
            union_find.union(group[0], index)

    arxiv_groups: dict[str, list[int]] = defaultdict(list)
    for index, row in enumerate(rows):
        if not row.get("doi") and row.get("arxiv_id"):
            arxiv_groups[str(row["arxiv_id"])].append(index)
    for group in arxiv_groups.values():
        for index in group[1:]:
            union_find.union(group[0], index)

    title_groups: dict[tuple[str, str], list[int]] = defaultdict(list)
    for index, row in enumerate(rows):
        if not row.get("doi") and not row.get("arxiv_id") and row.get("title_key") and row.get("year"):
            title_groups[(str(row["title_key"]), str(row["year"]))].append(index)
    for group in title_groups.values():
        for index in group[1:]:
            union_find.union(group[0], index)

    clusters: dict[int, list[int]] = defaultdict(list)
    for index in range(len(rows)):
        clusters[union_find.find(index)].append(index)

    title_years: dict[str, set[str]] = defaultdict(set)
    title_members: dict[str, list[int]] = defaultdict(list)
    for index, row in enumerate(rows):
        if row.get("title_key"):
            title_years[str(row["title_key"])].add(str(row.get("year") or ""))
            title_members[str(row["title_key"])].append(index)

    queue: list[dict[str, Any]] = []
    review_titles: set[str] = set()
    for title_key, years in title_years.items():
        if len(years) > 1 and "" not in years:
            members = title_members[title_key]
            queue.append({
                "title_key": title_key,
                "years": ";".join(sorted(years)),
                "n_records": len(members),
                "record_ids": ";".join(str(rows[i].get("record_id") or "") for i in members),
                "sources": ";".join(sorted({str(rows[i].get("source") or "") for i in members if rows[i].get("source")})),
                "doi_values": ";".join(sorted({str(rows[i].get("doi") or "") for i in members if rows[i].get("doi")})),
                "arxiv_values": ";".join(sorted({str(rows[i].get("arxiv_id") or "") for i in members if rows[i].get("arxiv_id")})),
                "reason": "same_normalized_title_different_years_not_auto_merged",
                "review_decision": "pending",
                "notes": "Possible preprint/journal versions or different works; require manual adjudication.",
            })
            review_titles.add(title_key)

    merged: list[dict[str, Any]] = []
    for members in clusters.values():
        first = rows[members[0]]
        sources = sorted({str(rows[i]["source"]) for i in members if rows[i].get("source")})
        versions = sorted({part for i in members for part in str(rows[i].get("versions_seen") or "").split(";") if part})
        abstract_candidates = [str(rows[i].get("abstract") or "") for i in members]
        abstract = max(abstract_candidates, key=len) if abstract_candidates else ""
        needs_review = first.get("title_key") in review_titles
        merged.append({
            **first,
            "record_ids": ";".join(str(rows[i].get("record_id") or "") for i in members),
            "n_source_records": len(members),
            "sources": ";".join(sources),
            "n_databases": len(sources),
            "versions_seen": ";".join(versions),
            "abstract": abstract,
            "abstract_available": bool(abstract),
            "dedup_status": "needs_review" if needs_review else ("auto_merged" if len(members) > 1 else "auto_unique"),
        })
    return merged, queue

