#!/usr/bin/env python3
"""Fix map points and district labels from the Address Lookup Service, offline.

Reads data/sources/als_lookup.json (fetched by scripts/fetch/als.py in GitHub
Actions) and changes data.json, so the change can be re-run and reviewed.
A candidate counts only if it passes the acceptance test in
scripts/hk_address.py: same street and street number as the church's address
(or, for an address with no number, the same building). The first lookup's
best candidate is used if it passes; otherwise the first passing candidate
from the shorter queries of the second pass.

1. Points. A church whose geocode flag is "ok", "district_mismatch" or
   "none" gets the verified point when it is more than MIN_MOVE_M away and the
   ALS's own district for it equals the district polygon it falls in (two
   sources agree), the ALS district also equals the church's listed district
   (except for "district_mismatch" records, whose label is the question), and,
   for a building-name match, the move is at most BUILDING_MAX_M and the
   match names the building itself, not only its estate or village: common
   block names (福安樓, 華明樓 ...) recur across Hong Kong, a hand check of the
   first run found most far building-name matches were a same-named block in
   another district, and an estate or village match places the estate, not
   the church. Moved points get g = "src:ALS verified (...)", and TPU (tp),
   DCCA (ca) and nearest MTR station (mt) are taken again from the new point
   with the methods that reproduce the existing values. Points that were
   corrected by hand ("fixed_district", "src:...") are not moved; where a
   verified ALS point is far from them they are listed for review.
2. District labels. A church flagged "district_mismatch" whose point is
   verified, and whose ALS district equals the polygon district at its point,
   takes that official district as `d`; the directory's district is kept in
   `dd`, and the flag becomes "fixed_district".
3. meta.coverage column 3 (churches per district) is recounted.

Logs: data/review/hk_point_moves.csv, data/review/hk_district_relabels.csv,
data/review/hk_unverified_points.csv (points no verified candidate supports).
Idempotent. Usage: python3 scripts/apply_als.py [--check]
Standard library only.
"""
import csv
import io
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate import inside_ring, polygons  # noqa: E402
from hk_address import building_cover, cand_parts, district, verify  # noqa: E402

MIN_MOVE_M = 50
BUILDING_MAX_M = 1000  # a building-name match farther than this is likely a same-named block elsewhere
FAR_M = 300
MOVABLE = {"ok", "district_mismatch", "none"}


def hav(la1, lo1, la2, lo2):
    r = 6371008.8
    p1, p2 = math.radians(la1), math.radians(la2)
    a = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lo2 - lo1) / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def locate(x, y, areas):
    for k, polys in areas.items():
        for poly in polys:
            if inside_ring(x, y, poly[0]) and not any(inside_ring(x, y, h) for h in poly[1:]):
                return k
    return None


def areas(path, key):
    return {f["properties"][key]: polygons(f["geometry"])
            for f in json.loads((ROOT / path).read_text(encoding="utf-8"))["features"]}


def table(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue()


def verified(addr, r):
    """(candidate, how, query) of the first candidate that passes the test, or None."""
    top = {"score": r["score"], "lat": r["lat"], "lon": r["lon"], **r["raw"]}
    how = verify(addr, r["raw"])
    if how:
        return top, how, r["query"]
    best = None
    for rt in r.get("retry", []):
        for c in rt["cands"]:
            h = verify(addr, c)
            if h and c.get("lat") is not None:
                key = (h == "number", building_cover(addr, cand_parts(c)[3]), c.get("score") or 0)
                if best is None or key > best[0]:
                    best = (key, c, h, rt["query"])
    return (best[1], best[2], best[3]) if best else None


def main():
    check = "--check" in sys.argv
    src = json.loads((ROOT / "data" / "sources" / "als_lookup.json").read_text(encoding="utf-8"))
    als, retrieved = src["results"], src["retrieved"]
    D = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    d18, tpu, dcca = areas("d18.json", "zh"), areas("tpu.json", "code"), areas("dcca.json", "code")
    stations = json.loads((ROOT / "mtr.json").read_text(encoding="utf-8"))["stations"]

    moves, relabels, unverified, far = [], [], [], []
    for c in D["churches"]:
        r = als.get(c["i"])
        if not r or r.get("lat") is None:
            continue
        v = verified(c["a"], r)
        g = c.get("g") or ""
        if v is None:
            if c.get("la") is not None and g in MOVABLE:
                unverified.append((c, r))
            continue
        cand, how, query = v
        la, lo = cand["lat"], cand["lon"]
        official = district(cand)
        where = locate(lo, la, d18)
        agree = official is not None and official == where
        m = hav(c["la"], c["lo"], la, lo) if c.get("la") is not None else None
        if g not in MOVABLE:
            if m is not None and m > FAR_M and not g.startswith("src:ALS verified"):
                far.append((c, cand, m, how))
            continue
        same_d = official == c.get("d") or g == "district_mismatch" or not c.get("d")
        near = how == "number" or (m is not None and m <= BUILDING_MAX_M
                                   and building_cover(c["a"], cand_parts(cand)[3], estates=False) >= 3)
        if agree and same_d and near and (m is None or m > MIN_MOVE_M):
            old = (c.get("la"), c.get("lo"), g, c.get("tp"), c.get("ca"))
            c["la"], c["lo"] = round(la, 5), round(lo, 5)
            c["g"] = f"src:ALS verified ({'street number' if how == 'number' else 'building'}, {retrieved})"
            c["tp"] = locate(lo, la, tpu) or c.get("tp")
            c["ca"] = locate(lo, la, dcca) or c.get("ca")
            s = min(stations, key=lambda s: hav(la, lo, s["la"], s["lo"]))
            c["mt"] = [s["zh"], s["en"], round(hav(la, lo, s["la"], s["lo"]))]
            moves.append((c, old, m, how, query, cand))
        if g == "district_mismatch" and agree and c.get("d") != official:
            relabels.append((c, c.get("d"), official, how))
            c["dd"] = c.get("d")
            c["d"] = official
            if not c["g"].startswith("src:ALS verified"):
                c["g"] = "fixed_district"

    per_d = Counter(c.get("d") for c in D["churches"])
    cov_changes = [(row[0], row[3], per_d[row[0]]) for row in D["meta"]["coverage"] if row[3] != per_d[row[0]]]
    for row in D["meta"]["coverage"]:
        row[3] = per_d[row[0]]

    changed = bool(moves or relabels or cov_changes)
    print(f"{len(moves)} points moved to a verified ALS point, {len(relabels)} district labels set to the "
          f"official district, {len(cov_changes)} district totals recounted; {len(unverified)} points not "
          f"verified by any ALS candidate; {len(far)} hand-corrected points more than {FAR_M} m from a "
          f"verified ALS point (listed only)")
    if check:
        if changed:
            sys.exit("apply_als.py would change data.json: run it")
        return
    rv = ROOT / "data" / "review"
    if changed or not (rv / "hk_point_moves.csv").exists():
        (rv / "hk_point_moves.csv").write_text(table(
            ["id", "name_zh", "district", "address", "verified_by", "als_query", "als_score", "metres_moved",
             "old_lat", "old_lon", "old_g", "new_lat", "new_lon", "old_tpu", "new_tpu", "old_dcca", "new_dcca"],
            [[c["i"], c.get("n") or c.get("e"), c.get("d") or "", c.get("a") or "", how, q, cand.get("score"),
              "" if m is None else round(m), o[0], o[1], o[2], c["la"], c["lo"], o[3], c["tp"], o[4], c["ca"]]
             for c, o, m, how, q, cand in moves]), encoding="utf-8")
        (rv / "hk_district_relabels.csv").write_text(table(
            ["id", "name_zh", "address", "directory_district", "official_district", "verified_by"],
            [[c["i"], c.get("n") or c.get("e"), c.get("a") or "", old, new, how]
             for c, old, new, how in relabels]), encoding="utf-8")
    (rv / "hk_unverified_points.csv").write_text(table(
        ["id", "name_zh", "district", "address", "g", "als_first_match_score", "note"],
        [[c["i"], c.get("n") or c.get("e"), c.get("d") or "", c.get("a") or "", c.get("g"), r["score"],
          "no ALS candidate on the same street and number (or same building): check the point by hand"]
         for c, r in unverified]
        + [[c["i"], c.get("n") or c.get("e"), c.get("d") or "", c.get("a") or "", c.get("g"), cand.get("score"),
            f"hand-corrected point is {round(m)} m from a verified ALS point ({how}): check which is right"]
           for c, cand, m, how in sorted(far, key=lambda t: -t[2])]), encoding="utf-8")
    if changed:
        (ROOT / "data.json").write_text(json.dumps(D, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
