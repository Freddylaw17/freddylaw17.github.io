#!/usr/bin/env python3
"""One-off data fix, 9 December 2026. Kept so the change can be audited and re-run.

1. Suspect map points are flagged, not "fixed". Where the map point lies in
   another borough than `borough`, more than BOUNDARY_M metres from its edge,
   the record gets point_check = "outside_borough" and point_borough = the
   borough the point is in, and a sentence is added to `uncertain`. `borough`
   is kept: a check of the postcode districts showed the listed borough
   matches the address in 96 of 113 such records and the point in only 3,
   so the point (and the ward taken from it) is what is usually wrong.
2. `location_precision` says how exact the map point is:
   building (OpenStreetMap church building), address (a geocoded address or
   postcode), ward_centroid (address withheld; point is the centre of its ward).
3. The note "Map point is the charity's contact address on the register ..."
   was attached to 2,252 records, but only 494 have a register contact address
   as their point. It is reworded for ward-centre points and removed where the
   point is a church building or worship address (location_basis says so).
4. `uncertain_tags` classifies the free-text `uncertain` note (text kept). The
   tags are automatic keyword labels, not a reviewed coding: in hand checks of
   random samples of 50 notes, 3 and 4 notes (6% and 8%) had a wrong or missing
   tag. Use them to filter, not to count precisely.

Idempotent: running it twice changes nothing the second time.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from validate import locate, polygons, edge_m, BOUNDARY_M  # noqa: E402
P = ROOT / "data" / "churches.json"
OLD = ("Map point is the charity's contact address on the register, which may be an "
       "office or a trustee's home rather than the place of worship.")
CENTROID = ("The register withholds the address (it may be a private home or office); "
            "the map point is the centre of its ward, not the place of worship.")

TAGS = [  # (tag, pattern) checked against the note, case-insensitive
    ("location", r"map point|postcode|address|parish-level point|centre of its ward|meets in|another church's building|hired|地址|現址|venue|同址"),
    ("denomination", r"denomination|oneness|baptist union|doctrine|tradition|diocese|affiliat|grouping|fiec|eastern catholic|methodist|屬 "),
    ("match", r"no registered charity|not matched|matched to|registered as a trust|several congregations|wider network|circuit"),
    ("source", r"openstreetmap|a church near you|wikipedia|from the church of england|secondary|from charity register|gcatholic|名錄|網上|photo caption|general knowledge|headline"),
    ("contact", r"website|e-?mail|phone|contact(?! address)"),
    ("people", r"pastor|vicar|\bdean\b|minister|priest|clergy|leader|\brector|superintendent|\brev\b|\brevd\b|incumbent|interregnum|聯絡人"),
    ("status", r"closed|非教會|not a church|現況|last updated|最後更新"),
    ("name", r"英文名|english name|name follows"),
    ("services", r"service|mass|evensong|worship time|sunday|主日|崇拜|times"),
    ("founding", r"\bfounded|\bfounding|\bfounder|establish|\best\.|history|predate|start year|\b1\d{3}s?\b|c\.\s?\d{3,4}"),
    ("finance", r"spend|income|accounts|\brank|£(?!100k registration)|reserves|trustees' report"),
    ("language", r"language|english|cantonese|mandarin|spanish|portuguese"),
    ("verified", r"checked on|verified|verification"),
    ("review", r"flagged|review|re-?check"),
]


def tags(note):
    t = [k for k, p in TAGS if re.search(p, note, re.I)]
    return t or ["other"]


def main():
    data = json.loads(P.read_text(encoding="utf-8"))
    bpolys = {f["properties"]["name"]: polygons(f["geometry"])
              for f in json.loads((ROOT / "data" / "boroughs.geojson").read_text(encoding="utf-8"))["features"]}
    n_b = n_note = 0
    for d in data:
        lb = d.get("location_basis") or ""
        if d.get("lat") is not None:
            where = locate(d["lon"], d["lat"], bpolys)
            if where and where != d["borough"] and edge_m(d["lon"], d["lat"], bpolys[d["borough"]]) > BOUNDARY_M:
                d["point_check"] = "outside_borough"
                d["point_borough"] = where
                note = (f"The map point lies in {where}, but the record lists {d['borough']}; "
                        "the point (and its ward) may be wrong.")
                if note not in (d.get("uncertain") or ""):
                    d["uncertain"] = ((d.get("uncertain") or "") + " " + note).strip()
                n_b += 1
        d["location_precision"] = ("ward_centroid" if lb.startswith("Address withheld")
                                   else "building" if lb.startswith("Church building (OpenStreetMap)")
                                   else "address")
        u = d.get("uncertain") or ""
        if OLD in u and not lb.startswith("Charity register contact address"):
            new = CENTROID if d["location_precision"] == "ward_centroid" else ""
            u = re.sub(r"\s+", " ", u.replace(OLD, new)).strip()
            d["uncertain"] = u or None
            n_note += 1
        d["uncertain_tags"] = tags(d["uncertain"]) if d.get("uncertain") else []
    P.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"points flagged outside their borough: {n_b}; location notes corrected: {n_note}")


if __name__ == "__main__":
    main()
