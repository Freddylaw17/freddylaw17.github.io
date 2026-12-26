#!/usr/bin/env python3
"""Build everything that is derived from the JSON source files in data/.

The JSON and GeoJSON files in data/ are the source of truth. This script writes:

  data/js/*.js                one per source file, which the map page loads
                              (each is `const NAME=<the JSON>;`, so the page
                              keeps working as plain <script> tags)
  data/churches.csv           one row per church
  data/church_finances.csv    one row per church per financial year
  data/wards.csv              one row per ward (684 wards)
  data/churches_points.geojson  every church as a point, for GIS tools

Run it after editing any JSON file:   python3 scripts/build.py
Check that the committed copies match: python3 scripts/build.py --check
Standard library only; output is deterministic.
"""
import csv
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# source file -> the JavaScript constant name the page expects
SOURCES = {
    "churches.json": "DATA",
    "attendance_reported.json": "AT",
    "donation_history.json": "DH",
    "boroughs.geojson": "GEO",
    "about.json": "META",
    "ward_languages.json": "LGD",
    "wards.json": "WD",
    "ward_boundaries.geojson": "WG",
}


def load(name):
    with open(DATA / name, encoding="utf-8") as f:
        return json.load(f)


def cell(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list) and all(not isinstance(x, (list, dict)) for x in v):
        return "; ".join(str(x) for x in v)
    if isinstance(v, (list, dict)):
        return json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    return v


def to_csv(rows, columns):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(columns)
    for r in rows:
        w.writerow([cell(r.get(c)) for c in columns])
    return buf.getvalue()


def columns_of(rows, drop=()):
    cols = []
    for r in rows:
        for k in r:
            if k not in cols and k not in drop:
                cols.append(k)
    return cols


def build():
    out = {}
    for fname, const in SOURCES.items():
        obj = load(fname)
        js = "const " + const + "=" + json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + ";\n"
        out["js/" + fname.rsplit(".", 1)[0] + ".js"] = js

    churches = load("churches.json")
    out["churches.csv"] = to_csv(churches, columns_of(churches, drop=("history",)))
    fin = [{"n": c["n"], "name": c["name"], **h} for c in churches for h in c.get("history") or []]
    out["church_finances.csv"] = to_csv(fin, columns_of(fin))

    wards = load("wards.json")
    out["wards.csv"] = to_csv(wards, columns_of(wards))

    feats = [
        {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [c["lon"], c["lat"]]},
            "properties": {k: v for k, v in c.items() if k not in ("lat", "lon", "history")},
        }
        for c in churches
    ]
    out["churches_points.geojson"] = (
        json.dumps({"type": "FeatureCollection", "features": feats}, ensure_ascii=False, separators=(",", ":"))
        + "\n"
    )
    return out


def main():
    check = "--check" in sys.argv
    stale = []
    for name, text in build().items():
        path = DATA / name
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != text:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"wrote data/{name}")
    if check:
        if stale:
            print("Out of date (run python3 scripts/build.py): " + ", ".join(stale))
            sys.exit(1)
        print("Derived files are up to date.")


if __name__ == "__main__":
    main()
