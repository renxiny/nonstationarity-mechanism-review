# -*- coding: utf-8 -*-
from __future__ import annotations

import hashlib
import html
import json
import re
import unittest
from pathlib import Path

from openalex_audit import (
    build_dedup_key,
    deduplicate_records,
    normalize_arxiv_id,
    normalize_doi,
    normalize_title,
    reconstruct_abstract,
)

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw" / "pilot" / "P-T4-OA-2015-2026.json"
CROSSREF = BASE / "validation" / "crossref_10.3390_app9245269.json"
CROSSREF_META = BASE / "validation" / "crossref_10.3390_app9245269.meta.json"


class IdentifierTests(unittest.TestCase):
    def test_doi_normalization(self) -> None:
        self.assertEqual(normalize_doi(" https://doi.org/10.1000/ABC "), "10.1000/abc")
        self.assertEqual(normalize_doi("doi: 10.1000/XYZ"), "10.1000/xyz")

    def test_arxiv_version_stripping(self) -> None:
        self.assertEqual(normalize_arxiv_id("arXiv:2605.17689v2"), ("2605.17689", "2"))
        self.assertEqual(normalize_arxiv_id("https://arxiv.org/pdf/2507.15079v3.pdf"), ("2507.15079", "3"))
        self.assertEqual(normalize_arxiv_id("10.48550/arXiv.2212.03281"), ("2212.03281", ""))

    def test_title_normalization_excludes_year(self) -> None:
        self.assertEqual(normalize_title("Time-Series: A  Study (2024)"), "time series a study 2024")
        self.assertNotIn("2024", normalize_title("Time-Series: A  Study"))


class AbstractTests(unittest.TestCase):
    def test_reconstruction_rejects_gap(self) -> None:
        with self.assertRaises(ValueError):
            reconstruct_abstract({"a": [0], "b": [2]})

    def test_reconstruction_rejects_conflict(self) -> None:
        with self.assertRaises(ValueError):
            reconstruct_abstract({"a": [0], "b": [0]})

    def test_known_record_matches_crossref(self) -> None:
        raw = json.loads(RAW.read_text(encoding="utf-8"))
        record = next(
            item for item in raw["results"]
            if normalize_doi(item.get("doi")) == "10.3390/app9245269"
        )
        reconstructed = reconstruct_abstract(record["abstract_inverted_index"])

        meta = json.loads(CROSSREF_META.read_text(encoding="utf-8"))
        payload = CROSSREF.read_bytes()
        self.assertEqual(hashlib.sha256(payload).hexdigest(), meta["sha256"])
        crossref = json.loads(payload)["message"]["abstract"]
        expected = html.unescape(re.sub(r"<[^>]+>", " ", crossref))
        expected = re.sub(r"\s+", " ", expected).strip()
        self.assertEqual(reconstructed, expected)


class DedupTests(unittest.TestCase):
    @staticmethod
    def row(record_id: str, title: str, year: str, *, doi: str = "", arxiv: str = "", source: str = "OpenAlex") -> dict:
        return {
            "record_id": record_id,
            "title": title,
            "title_key": normalize_title(title),
            "year": year,
            "doi": doi,
            "arxiv_id": arxiv,
            "versions_seen": "",
            "source": source,
            "abstract": "",
            "dedup_status": "",
        }

    def test_title_year_collision_enters_review_queue(self) -> None:
        rows = [
            self.row("A", "A useful study", "2024"),
            self.row("B", "A-useful study", "2025"),
        ]
        merged, queue = deduplicate_records(rows)
        self.assertEqual(len(merged), 2)
        self.assertEqual(len(queue), 1)
        self.assertEqual(queue[0]["reason"], "same_normalized_title_different_years_not_auto_merged")
        self.assertTrue(all(item["dedup_status"] == "needs_review" for item in merged))

    def test_doi_merge_records_all_sources(self) -> None:
        rows = [
            self.row("A", "One work", "2024", doi="10.1/x", source="OpenAlex"),
            self.row("B", "One work", "2024", doi="10.1/x", source="Crossref"),
        ]
        merged, queue = deduplicate_records(rows)
        self.assertEqual(len(merged), 1)
        self.assertEqual(merged[0]["n_databases"], 2)
        self.assertEqual(merged[0]["sources"], "Crossref;OpenAlex")
        self.assertFalse(queue)

    def test_dedup_key_priority_and_title_has_no_year(self) -> None:
        self.assertEqual(build_dedup_key("10.1/x", "2507.1", "A"), "doi:10.1/x")
        self.assertEqual(build_dedup_key("", "2507.1", "A"), "arxiv:2507.1")
        key = build_dedup_key("", "", "A Study 2024")
        self.assertTrue(key.startswith("title:a study"))


if __name__ == "__main__":
    unittest.main()

