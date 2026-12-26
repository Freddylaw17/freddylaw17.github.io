#!/usr/bin/env python3
"""One-off data fix, 9 December 2026. Kept so the change can be audited and re-run.

1. 000449 (中華基督教禮賢會梨木樹堂) was flagged g = "district_mismatch", but its
   point, its district (荃灣區) and its DCCA (K19) agree: the district had been
   corrected without the flag being updated. It becomes "fixed_district",
   the flag the other corrected records use.
2. meta.ird (the "Is the list right?" figures on the Research page) was
   counted before two churches were removed: it said 859 / 456 / 242 for
   1,557 churches. It is recounted from the `ird` field of each church.
   scripts/validate.py now checks that these figures equal the counts.

Idempotent. Writes data.json in its existing format (compact, no final newline).
"""
import json
from collections import Counter
from pathlib import Path

P = Path(__file__).resolve().parents[2] / "data.json"


def main():
    D = json.loads(P.read_text(encoding="utf-8"))
    for c in D["churches"]:
        if c["i"] == "000449" and c.get("g") == "district_mismatch":
            c["g"] = "fixed_district"
            print("000449: district_mismatch -> fixed_district")
    n = Counter(c.get("ird") for c in D["churches"])
    new = {"n": n["n"], "x": n["x"], "p": n["p"]}
    if D["meta"]["ird"] != new:
        print(f"meta.ird: {D['meta']['ird']} -> {new}")
        D["meta"]["ird"] = new
    P.write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
