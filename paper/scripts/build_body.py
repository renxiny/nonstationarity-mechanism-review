# -*- coding: utf-8 -*-
"""Validate the canonical revised body without regenerating or overwriting it.

The manuscript text is the reviewed source of record. Earlier drafts of this
repository used a generator that could silently replace the reviewed body with
an older version. This script deliberately performs validation only.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]
BODY = BASE / "body_revised_v2.tex"
FINAL_25 = {
    "ZHEXT01Zhou2025", "ZHEXT02Geng2026", "ZHEXT03Li2025",
    "ZHEXT07Feng2025", "ZHEXT08Liu2025", "ZHEXT11Chen2024",
    "ZHEXT17Zhen2022", "ZHEXT18Wang2022", "ZHEXT19Wu2022",
    "ZHEXT22Zhang2022", "ZHEXT25Wang2022", "ZHEXT28Xu2020",
    "ZHEXT29Wang2021", "ZHEXT30Zhao2020", "ZHEXT31Wang2019",
    "ZHEXT32Zhang2019", "ZHEXT34Cao2018", "ZHEXT36Xu2018",
    "ZHEXT37Wang2018", "ZHEXT38Kang2018", "ZHEXT41Zhang2017",
    "ZHEXT42Wang2016", "ZHEXT46Li2015", "ZHEXT48Su2016",
    "ZHEXT50Zhang2015",
}
REMOVED_PREFIXES = {
    f"ZHEXT{i:02d}" for i in [
        4, 5, 6, 9, 10, 12, 13, 14, 15, 16, 20, 21, 23, 24, 26,
        27, 33, 35, 39, 40, 43, 44, 45, 47, 49,
    ]
}
CITE_RE = re.compile(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\])?\s*\{([^}]*)\}")


def main() -> None:
    if not BODY.exists():
        raise FileNotFoundError(BODY)
    text = BODY.read_text(encoding="utf-8")
    commands = [(m.group(1), [x.strip() for x in m.group(1).split(",") if x.strip()])
                for m in CITE_RE.finditer(text)]
    keys = {key for _, group in commands for key in group}
    chinese = {key for key in keys if key.startswith("ZHEXT")}
    if len(keys) != 126:
        raise ValueError(f"Expected 126 unique cited keys, got {len(keys)}")
    if chinese != FINAL_25:
        raise ValueError(f"Chinese key mismatch: missing={sorted(FINAL_25-chinese)}, extra={sorted(chinese-FINAL_25)}")
    removed_hits = sorted(key for key in keys if any(key.startswith(prefix) for prefix in REMOVED_PREFIXES))
    if removed_hits:
        raise ValueError(f"Removed keys remain in body: {removed_hits}")
    if any(len(group) > 4 for _, group in commands):
        raise ValueError("A citation command contains more than four keys")

    partners: dict[str, set[str]] = defaultdict(set)
    for block in re.split(r"\n\s*\n", text):
        block_keys = {
            key for group in CITE_RE.findall(block)
            for key in (x.strip() for x in group.split(",")) if key
        }
        for key in block_keys:
            partners[key].update(block_keys - {key})
    weak = sorted(key for key in FINAL_25 if len(partners[key]) < 1)
    if weak:
        raise ValueError(f"Chinese extension keys missing a multi-source unit: {weak}")

    print(json.dumps({
        "body": str(BODY),
        "unique_citation_keys": len(keys),
        "chinese_extension_keys": len(chinese),
        "citation_commands": len(commands),
        "max_keys_per_command": max(len(group) for _, group in commands),
        "removed_key_hits": 0,
        "status": "body_valid",
        "mode": "validation_only_no_rewrite",
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
