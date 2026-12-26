#!/usr/bin/env python3
"""Check the data for errors. Exits non-zero if any check fails.

  python3 scripts/validate.py                 run every check
  python3 scripts/validate.py --update-known  rewrite data/known_issues.json
                                              from the mismatches found now

Checks:
  1. Every church has the required fields, with the right types, and a
     unique id `n`.
  2. Every point lies inside Greater London (data/boroughs.geojson).
  3. Every borough and ward a church names exists; wards.json and
     ward_boundaries.geojson describe the same 684 wards; every key in
     attendance_reported.json is a church id.
  4. Every point lies inside the borough (`borough`) and the ward (`wc`) its
     record names, and the ward belongs to that borough (wards.json).
     A mismatch is a boundary case if the point lies within BOUNDARY_M metres
     of the named area's edge: the ward and borough layers are drawn at
     different detail, so a point on a boundary can fall either side.
     Every mismatch, with its distance, is listed in data/known_issues.json.
     A new mismatch fails the check, a listed one that no longer occurs fails
     too (so the list stays exact), and any mismatch farther than BOUNDARY_M
     from the edge fails until it is fixed.
  5. `location_precision` is building, address, postcode or ward_centroid, and is
     ward_centroid exactly when the address is withheld.
  6. A point more than BOUNDARY_M inside another borough must carry
     point_check = "outside_borough" and point_borough = that borough (it is
     then listed under point_suspect, not failed); a flag that no longer
     holds fails.

Standard library only.
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
KNOWN = DATA / "known_issues.json"

REQUIRED = {
    "n": str, "name": str, "borough": str, "lat": float, "lon": float,
    "wc": str, "wn": str, "src": str, "location_basis": str,
}

BOUNDARY_M = 100
PRECISION = {"building", "address", "postcode", "ward_centroid"}

errors = []


def fail(msg):
    errors.append(msg)


def inside_ring(x, y, ring):
    c = False
    for i in range(len(ring)):
        x1, y1 = ring[i]
        x2, y2 = ring[i - 1]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def polygons(geometry):
    return [geometry["coordinates"]] if geometry["type"] == "Polygon" else geometry["coordinates"]


def inside(lon, lat, polys):
    return any(
        inside_ring(lon, lat, p[0]) and not any(inside_ring(lon, lat, h) for h in p[1:])
        for p in polys
    )


def edge_m(lon, lat, polys):
    """Distance in metres from a point to the nearest edge of the polygons."""
    kx, ky = math.cos(math.radians(lat)) * 111320, 110540
    best = math.inf
    for p in polys:
        for ring in p:
            for i in range(len(ring)):
                ax, ay = (ring[i - 1][0] - lon) * kx, (ring[i - 1][1] - lat) * ky
                bx, by = (ring[i][0] - lon) * kx, (ring[i][1] - lat) * ky
                dx, dy = bx - ax, by - ay
                L = dx * dx + dy * dy
                t = 0 if L == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / L))
                best = min(best, math.hypot(ax + t * dx, ay + t * dy))
    return best


def locate(lon, lat, areas):
    for key, polys in areas.items():
        if inside(lon, lat, polys):
            return key
    return None


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def main():
    update = "--update-known" in sys.argv

    boroughs = {f["properties"]["name"]: polygons(f["geometry"]) for f in load("boroughs.geojson")["features"]}
    if len(boroughs) != 33:
        fail(f"boroughs.geojson: expected 33 London boroughs (incl. City), found {len(boroughs)}")

    ward_shapes = {f["properties"]["ward24_code"]: polygons(f["geometry"]) for f in load("ward_boundaries.geojson")["features"]}
    wards = load("wards.json")
    ward_codes = [w["c"] for w in wards]
    if len(set(ward_codes)) != len(ward_codes):
        fail("wards.json: duplicate ward codes")
    if set(ward_codes) != set(ward_shapes):
        fail("wards.json and ward_boundaries.geojson list different wards: "
             + ", ".join(sorted(set(ward_codes) ^ set(ward_shapes))[:10]))
    for w in wards:
        if w.get("b") not in boroughs:
            fail(f"wards.json {w['c']}: borough {w.get('b')!r} is not in boroughs.geojson")

    ward_borough = {w["c"]: w.get("b") for w in wards}
    churches = load("churches.json")
    ids = set()
    found = {"borough": {}, "ward": {}, "ward_borough": {}, "point_suspect": {}}
    for i, r in enumerate(churches):
        rid = r.get("n", f"row {i}")
        for k, t in REQUIRED.items():
            v = r.get(k)
            ok = (isinstance(v, t) or (t is float and isinstance(v, int))) and not isinstance(v, bool)
            if not ok:
                fail(f"churches.json {rid}: field '{k}' should be {t.__name__}, got {v!r}")
        if rid in ids:
            fail(f"churches.json: duplicate id {rid}")
        ids.add(rid)
        if r.get("borough") not in boroughs:
            fail(f"churches.json {rid}: borough {r.get('borough')!r} is not in boroughs.geojson")
        if r.get("wc") not in ward_shapes:
            fail(f"churches.json {rid}: ward {r.get('wc')!r} is not in ward_boundaries.geojson")
            continue
        prec = r.get("location_precision")
        if prec not in PRECISION:
            fail(f"churches.json {rid}: location_precision {prec!r} not one of {sorted(PRECISION)}")
        elif (prec == "ward_centroid") != (r.get("location_basis") or "").startswith("Address withheld"):
            fail(f"churches.json {rid}: location_precision {prec!r} disagrees with location_basis")
        lat, lon = r.get("lat"), r.get("lon")
        if not (isinstance(lat, (int, float)) and isinstance(lon, (int, float))):
            continue
        where = locate(lon, lat, boroughs)
        if where is None:
            fail(f"churches.json {rid} ({r.get('name')}): point {lat},{lon} is outside Greater London")
            continue
        flagged = r.get("point_check") == "outside_borough"
        if r.get("point_check") not in (None, "outside_borough"):
            fail(f"churches.json {rid}: point_check {r.get('point_check')!r} is not 'outside_borough'")
        if flagged:
            dist = round(edge_m(lon, lat, boroughs[r["borough"]]))
            if where == r["borough"] or r.get("point_borough") != where or dist <= BOUNDARY_M:
                fail(f"churches.json {rid}: flagged outside_borough, but the point is in {where} "
                     f"({dist} m from {r['borough']}'s edge; point_borough {r.get('point_borough')!r})")
            found["point_suspect"][rid] = {
                "name": r["name"], "named": r["borough"], "point_in": where, "edge_m": dist,
                "postcode": r.get("postcode") or "", "address": r.get("address") or "",
            }
        elif r.get("point_borough") is not None:
            fail(f"churches.json {rid}: point_borough set without point_check")
        if where != r["borough"] and not flagged:
            found["borough"][rid] = {
                "name": r["name"], "named": r["borough"], "point_in": where,
                "edge_m": round(edge_m(lon, lat, boroughs[r["borough"]])),
                "address": r.get("address") or "", "location_basis": r["location_basis"],
            }
        if not inside(lon, lat, ward_shapes[r["wc"]]):
            found["ward"][rid] = {
                "name": r["name"], "named": f"{r['wn']} ({r['wc']})",
                "point_in": locate(lon, lat, ward_shapes) or "no ward (on a boundary or in a gap)",
                "edge_m": round(edge_m(lon, lat, ward_shapes[r["wc"]])),
                "location_basis": r["location_basis"],
            }
        if ward_borough.get(r["wc"]) != r["borough"] and not flagged:
            found["ward_borough"][rid] = {
                "name": r["name"], "named": r["borough"],
                "ward": f"{r['wn']} ({r['wc']}), in {ward_borough.get(r['wc'])}",
                "edge_m": round(edge_m(lon, lat, boroughs[r["borough"]])),
                "location_basis": r["location_basis"],
            }
    print(f"churches.json: {len(churches)} records checked")

    extra = set(load("attendance_reported.json")) - ids
    if extra:
        fail(f"attendance_reported.json: {len(extra)} key(s) are not church ids, e.g. {sorted(extra)[:5]}")

    if update:
        doc = {
            "about": "Points that fall outside the borough or ward their record names "
                     "(borough, ward), and records whose ward lies in another borough "
                     "(ward_borough). edge_m is the distance from the point to the named "
                     f"area's edge; all are within {BOUNDARY_M} m, so they are boundary cases: "
                     "the ward and borough layers are drawn at different detail. "
                     "point_suspect lists records whose point lies more than "
                     f"{BOUNDARY_M} m inside another borough (point_check = outside_borough): "
                     "the listed borough usually matches the address, so the point and its ward "
                     "need checking. "
                     "Regenerate with: python3 scripts/validate.py --update-known",
            **{k: dict(sorted(v.items())) for k, v in found.items()},
        }
        KNOWN.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("wrote data/known_issues.json (" + ", ".join(f"{len(v)} {k}" for k, v in found.items()) + ")")
    else:
        known = json.loads(KNOWN.read_text(encoding="utf-8")) if KNOWN.exists() else {}
        for kind in found:
            for rid in sorted(set(found[kind]) - set(known.get(kind, {}))):
                f = found[kind][rid]
                fail(f"churches.json {rid} ({f['name']}): new {kind} mismatch, {f['edge_m']} m from the edge: {f}")
            for rid in sorted(set(known.get(kind, {})) - set(found[kind])):
                fail(f"{kind} mismatch {rid} is fixed: run python3 scripts/validate.py --update-known")
            n = len(set(found[kind]) & set(known.get(kind, {})))
            print(f"{n} known {kind} record(s), flagged for review (point_check)" if kind == "point_suspect"
                  else f"{n} known {kind} mismatch(es), all boundary cases")
    for kind, items in found.items():
        if kind == "point_suspect":
            continue
        for rid, f in items.items():
            if f["edge_m"] > BOUNDARY_M:
                fail(f"churches.json {rid} ({f['name']}): {kind} mismatch {f['edge_m']} m from the edge, "
                     f"more than {BOUNDARY_M} m: fix the point or the field")

    if errors:
        print(f"\n{len(errors)} problem(s):")
        for e in errors:
            print("  - " + e)
        sys.exit(1)
    print("All checks passed.")


if __name__ == "__main__":
    main()
