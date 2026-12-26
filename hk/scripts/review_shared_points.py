#!/usr/bin/env python3
"""List churches that share exactly the same map point, and say whether that is expected.

Writes data/review/hk_shared_points.csv (one row per church, grouped).
Usage:
  python3 scripts/review_shared_points.py          write the file
  python3 scripts/review_shared_points.py --check  fail if the file is out of date

Each group of churches at one point gets a class:
  same_building     the addresses name the same building (a short building
                    name such as 麗和閣 or 南豐中心 found in each other's
                    address), or the same street and an overlapping street
                    number (only the floor or unit differs).
                    Expected: several congregations rent floors of one block.
  different_address at least one address names another building or street
                    number. The geocoder probably snapped them to one point,
                    so at least one point is likely wrong: check these.
  missing_address   at least one church in the group has no address.

The test is a text rule, not a lookup: an address written two ways (for
example with and without the building name) can land in different_address.
Standard library only.
"""
import csv
import io
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "review" / "hk_shared_points.csv"

SUFFIX = ("商業大廈|商業中心|工業大廈|大廈|大樓|中心|商場|廣場|花園|閣|苑|邨|村|小學|中學|學校|書院|"
          "Building|Centre|Center|Plaza|Mansion|Court|House|Tower")
FLOOR = re.compile(r"(地下|地舖|\d+\s*字?樓|[一二三四五六七八九十]+字?樓|\d+/F|G/F|全層|室|舖|座)")
CN_NUM = {c: str(i) for i, c in enumerate("〇一二三四五六七八九")}
FULL = str.maketrans("０１２３４５６７８９ＡＢ－—", "0123456789AB--")


def norm(addr):
    a = re.sub(r"\s+", "", (addr or "")).translate(FULL)
    a = a.replace("廣埸", "廣場").replace("大樓", "大廈")
    a = re.sub(r"([一二三四五六七八九])號", lambda m: CN_NUM[m.group(1)] + "號", a)
    return a


def cores(a):
    """Short building names (2 or 3 characters + suffix) before the first floor/unit marker."""
    head = FLOOR.split(a)[0]
    out = set()
    for n in (2, 3):
        out |= {m.group(0) for m in re.finditer(r"[\u4e00-\u9fff?A-Za-z]{%d}(?:%s)" % (n, SUFFIX.replace("大樓|", "")), head)}
    return {c for c in out if not re.search(r"(道|街|路|里)", c)}


def numbers(a):
    """(street, lo, hi) for each 'street + number[-number]號' in the address."""
    out = set()
    for st, lo, hi in re.findall(r"([\u4e00-\u9fff]{2})(\d+)(?:-(\d+))?號", a):
        out.add((st, int(lo), int(hi or lo)))
    return out


def keys(addr):
    a = norm(addr)
    return cores(a) | {f"{st}{lo}" + (f"-{hi}" if hi != lo else "") for st, lo, hi in numbers(a)}


def same(a, b):
    na, nb = norm(a), norm(b)
    if any(c in nb for c in cores(na)) or any(c in na for c in cores(nb)):
        return True
    return any(s1 == s2 and l1 <= h2 and l2 <= h1
               for s1, l1, h1 in numbers(na) for s2, l2, h2 in numbers(nb))


def classify(group):
    if any(not (c.get("a") or "").strip() for c in group):
        return "missing_address"
    parent = list(range(len(group)))

    def find(i):
        while parent[i] != i:
            i = parent[i]
        return i
    for i in range(len(group)):
        for j in range(i + 1, len(group)):
            if same(group[i]["a"], group[j]["a"]):
                parent[find(i)] = find(j)
    return "same_building" if len({find(i) for i in range(len(group))}) == 1 else "different_address"


def build():
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    pts = defaultdict(list)
    for c in data["churches"]:
        if c.get("la") is not None and c.get("lo") is not None:
            pts[(c["la"], c["lo"])].append(c)
    groups = sorted((v for v in pts.values() if len(v) > 1), key=lambda v: (v[0]["la"], v[0]["lo"]))
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["group", "class", "size", "lat", "lon", "id", "name_zh", "district", "address",
                "geocode_quality", "venue_type", "keys"])
    summary = defaultdict(lambda: [0, 0])
    for gi, g in enumerate(groups, 1):
        cls = classify(g)
        summary[cls][0] += 1
        summary[cls][1] += len(g)
        for c in sorted(g, key=lambda c: c["i"]):
            w.writerow([gi, cls, len(g), c["la"], c["lo"], c["i"], c.get("n") or c.get("e") or "",
                        c.get("d") or "", c.get("a") or "", c.get("g") or "", c.get("v") or "",
                        "; ".join(sorted(keys(c.get("a"))))])
    return buf.getvalue(), dict(summary), len(groups)


def main():
    text, summary, n = build()
    line = f"{n} shared points: " + ", ".join(f"{k} {v[0]} groups / {v[1]} churches"
                                               for k, v in sorted(summary.items()))
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT.relative_to(ROOT)} is out of date: run python3 scripts/review_shared_points.py")
            sys.exit(1)
        print(line)
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print(line)


if __name__ == "__main__":
    main()
