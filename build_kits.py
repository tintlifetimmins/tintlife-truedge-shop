#!/usr/bin/env python3
"""Write kit text from kits.json into the static shop pages.

The shop is static and SEO-indexed, so this script bakes the kit sentences
into the HTML between marker comments. It does not add any client-side fetch.
Run from the repo root (or anywhere): python3 build_kits.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KITS_PATH = ROOT / "kits.json"

TARGETS = (
    (ROOT / "mini.html", "mini"),
    (ROOT / "mini_sections.html", "mini"),
    (ROOT / "index.html", "full-size"),
)


def _markers(key: str) -> tuple[str, str]:
    return f"<!--kit:{key}-->", f"<!--/kit:{key}-->"


def main() -> int:
    kits = json.loads(KITS_PATH.read_text(encoding="utf-8"))
    status = 0
    for path, key in TARGETS:
        if key not in kits or "shop_html" not in kits[key]:
            print(f"{KITS_PATH.name}: missing {key}.shop_html", file=sys.stderr)
            return 1
        start, end = _markers(key)
        text = path.read_text(encoding="utf-8")
        if start not in text or end not in text:
            print(f"{path.name}: missing {start} / {end} markers", file=sys.stderr)
            return 1
        pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
        replacement = start + kits[key]["shop_html"] + end
        updated, n = pattern.subn(replacement, text, count=1)
        if n != 1:
            print(f"{path.name}: expected 1 kit block, found {n}", file=sys.stderr)
            return 1
        if updated == text:
            print(f"unchanged {path.name}")
        else:
            path.write_text(updated, encoding="utf-8")
            print(f"updated {path.name}")
    return status


if __name__ == "__main__":
    raise SystemExit(main())
