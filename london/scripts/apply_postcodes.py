#!/usr/bin/env python3
"""Move map points that disagree with their own postcode to the postcode's centre.

Reads data/sources/postcodes_io.json (fetched by scripts/fetch/postcodes.py in
GitHub Actions) and changes data/churches.json offline, so the change can be
re-run and reviewed. A point is moved only when all of these hold:

  * the record has a full postcode found in the ONS Postcode Directory, and
    that postcode lies in the borough the record lists;
  * either the point is flagged point_check = "outside_borough", or the record
    says its point comes from an address or postcode (location_precision
    "address") and the point is more than MOVE_M metres from the postcode.

Moved records get location_precision "postcode", their ward (wc, wn) taken
again from the new point, the point flag cleared, and a sentence in
location_basis. Every move is logged with the old and new point in
data/review/london_point_moves.csv. Records left alone that still disagree
with their postcode are listed in data/review/london_postcode_disagree.csv.

Ward-level figures in data/wards.json (church counts and the measures built
on them) are not recomputed here.

Idempotent: a moved point sits on its postcode, so a second run moves nothing.
Usage: python3 scripts/apply_postcodes.py [--check]
Standard library only.
"""
import csv
import io
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validate import locate, polygons, edge_m  # noqa: E402

DATA = ROOT / "data"
MOVE_M = 500
FLAG_NOTE = re.compile(r"\s*The map point lies in [^;]+; the point \(and its ward\) may be wrong\.")


def dist(lat1, lon1, lat2, lon2):
    kx = math.cos(math.radians((lat1 + lat2) / 2)) * 111320
    return math.hypot((lon1 - lon2) * kx, (lat1 - lat2) * 110540)


def norm(pc):
    return re.sub(r"\s+", " ", (pc or "").upper().strip())


def main():
    check = "--check" in sys.argv
    src = json.loads((DATA / "sources" / "postcodes_io.json").read_text(encoding="utf-8"))
    pcs, retrieved = src["results"], src["retrieved"]
    churches = json.loads((DATA / "churches.json").read_text(encoding="utf-8"))
    boroughs = {f["properties"]["name"]: polygons(f["geometry"])
                for f in json.loads((DATA / "boroughs.geojson").read_text(encoding="utf-8"))["features"]}
    wards = {f["properties"]["ward24_code"]: polygons(f["geometry"])
             for f in json.loads((DATA / "ward_boundaries.geojson").read_text(encoding="utf-8"))["features"]}
    wjson = json.loads((DATA / "wards.json").read_text(encoding="utf-8"))
    ward_name = {w["c"]: w["n"] for w in wjson}
    ward_borough = {w["c"]: w["b"] for w in wjson}

    moves, disagree = [], []
    for d in churches:
        p = pcs.get(norm(d.get("postcode")))
        if not p or p["lat"] is None or d.get("lat") is None:
            continue
        m = dist(d["lat"], d["lon"], p["lat"], p["lon"])
        flagged = d.get("point_check") == "outside_borough"
        if not (flagged or (d["location_precision"] == "address" and m > MOVE_M)):
            if m > MOVE_M and d["location_precision"] != "postcode":
                disagree.append((d, p, m, "building point far from its postcode: check which is right"))
            continue
        pb = locate(p["lon"], p["lat"], boroughs)
        if pb != d["borough"]:
            disagree.append((d, p, m, f"postcode lies in {pb}, record lists {d['borough']}: not moved"))
            continue
        wc = locate(p["lon"], p["lat"], wards)
        if not wc:  # in a gap between ward polygons (often at the river): nearest ward in the borough
            wc = min((c for c in wards if ward_borough.get(c) == pb),
                     key=lambda c: edge_m(p["lon"], p["lat"], wards[c]))
        old = (d["lat"], d["lon"], d["wc"], d.get("wn"))
        d["lat"], d["lon"] = round(p["lat"], 6), round(p["lon"], 6)
        d["wc"], d["wn"] = wc, ward_name.get(wc, d.get("wn"))
        d["location_precision"] = "postcode"
        note = (f" Point moved to the centre of postcode {norm(d['postcode'])} "
                f"(ONS Postcode Directory via postcodes.io, {retrieved}): it was {round(m)} m away.")
        d["location_basis"] = (d.get("location_basis") or "").rstrip() + note
        if flagged:
            d.pop("point_check", None)
            d.pop("point_borough", None)
            d["uncertain"] = FLAG_NOTE.sub("", d.get("uncertain") or "").strip() or None
        moves.append((d, old, m, "flagged outside_borough" if flagged else f"more than {MOVE_M} m from postcode"))

    def table(header, rows):
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
        return buf.getvalue()

    print(f"{len(moves)} points to move, {len(disagree)} left for review")
    if check:
        if moves:
            sys.exit("apply_postcodes.py would move points: run it")
        return
    if not moves and (DATA / "review" / "london_point_moves.csv").exists():
        log = None  # keep the log of the earlier run
    else:
        log = table(["id", "name", "postcode", "reason", "metres_moved", "old_lat", "old_lon", "old_ward",
                     "new_lat", "new_lon", "new_ward"],
                    [[d["n"], d["name"], norm(d["postcode"]), why, round(m), o[0], o[1], f"{o[3]} ({o[2]})",
                      d["lat"], d["lon"], f"{d.get('wn')} ({d['wc']})"] for d, o, m, why in moves])
    (DATA / "review").mkdir(exist_ok=True)
    if log is not None:
        (DATA / "review" / "london_point_moves.csv").write_text(log, encoding="utf-8")
    (DATA / "review" / "london_postcode_disagree.csv").write_text(table(
        ["id", "name", "borough", "postcode", "postcode_borough", "metres", "location_precision",
         "location_basis", "note"],
        [[d["n"], d["name"], d["borough"], norm(d["postcode"]), p.get("borough") or "", round(m),
          d["location_precision"], d.get("location_basis") or "", why]
         for d, p, m, why in sorted(disagree, key=lambda t: -t[2])]), encoding="utf-8")
    if moves:
        (DATA / "churches.json").write_text(json.dumps(churches, ensure_ascii=False, indent=1) + "\n",
                                            encoding="utf-8")


if __name__ == "__main__":
    main()
