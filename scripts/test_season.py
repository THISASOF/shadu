"""Run: python scripts/test_season.py"""
import json
import re
from datetime import date
from pathlib import Path

from season import ROOT, SEASONS_DIR, apply, is_active, load_seasons

# Plain window and one that wraps over New Year.
assert is_active("11-20", "11-01", "12-15")
assert not is_active("12-16", "11-01", "12-15")
assert is_active("12-31", "12-01", "01-01") and is_active("01-01", "12-01", "01-01")
assert not is_active("01-02", "12-01", "01-01")

index = (ROOT / "index.html").read_text(encoding="utf-8")
llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
seasons = load_seasons(SEASONS_DIR)

for day, expected in [(date(2026, 12, 7), 2), (date(2026, 11, 10), 1), (date(2026, 12, 31), 1), (date(2027, 3, 1), 0)]:
    out, out_llms, active = apply(index, llms, day, seasons)
    assert len(active) == expected, (day, active)
    assert apply(out, out_llms, day, seasons)[0] == out, "not idempotent"
    graph = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', out, re.S)[1])["@graph"]
    faq = next(n for n in graph if n["@type"] == "FAQPage")
    assert len(faq["mainEntity"]) == out.count('<summary role="listitem">'), day
    assert ('id="temporada"' in out) == bool(expected)
    assert ("## Temporada actual" in out_llms) == bool(expected)

print("ok")
