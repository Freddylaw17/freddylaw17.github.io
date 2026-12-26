#!/usr/bin/env python3
"""Derive open-data exports (CSV, GeoJSON) from data.json.

data.json is the source the map page loads; everything in exports/ is
generated from it. Run with --check to fail if exports/ is out of date.
"""
import csv, io, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "exports"

# Short keys used in data.json -> readable column names.
CHURCH_COLS = [
    ("i", "id"), ("n", "name_zh"), ("e", "name_en"), ("t", "tradition"),
    ("f", "family"), ("den", "denomination"), ("d", "district"), ("dd", "district_listed"), ("a", "address"),
    ("p", "phone"), ("w", "website"), ("ws", "website_status"), ("l", "languages"),
    ("lb", "language_basis"), ("v", "venue_type"), ("mp", "multi_premises"),
    ("la", "lat"), ("lo", "lon"), ("g", "geocode_quality"), ("tp", "tpu"),
    ("ca", "dcca"), ("ird", "ird_s88_status"), ("irdn", "ird_s88_name"),
    ("s", "sources"), ("u", "source_url"), ("vd", "verified_date"),
]


def cell(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list) and all(not isinstance(x, (dict, list)) for x in v):
        return "; ".join(str(x) for x in v)
    if isinstance(v, (dict, list)):
        return json.dumps(v, ensure_ascii=False, separators=(",", ":"))
    return str(v)


def church_row(c):
    row = {name: cell(c.get(k)) for k, name in CHURCH_COLS}
    mt = c.get("mt") or [None, None, None]
    row["nearest_mtr_zh"], row["nearest_mtr_en"], row["nearest_mtr_m"] = (cell(x) for x in mt)
    fy = c.get("fy") or {}
    row["founded_year"] = cell(fy.get("y"))
    row["founded_source"] = cell(fy.get("u"))
    att = c.get("att") or {}
    row["attendance"] = cell(att.get("n"))
    row["attendance_source"] = cell(att.get("u"))
    return row


def to_csv(rows, cols):
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: cell(r.get(k)) for k in cols})
    return buf.getvalue()


def plain_csv(items):
    cols = []
    for it in items:
        for k in it:
            if k not in cols:
                cols.append(k)
    return to_csv(items, cols)


def build():
    d = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    out = {}
    rows = [church_row(c) for c in d["churches"]]
    cols = [n for _, n in CHURCH_COLS] + ["nearest_mtr_zh", "nearest_mtr_en", "nearest_mtr_m",
                                          "founded_year", "founded_source", "attendance", "attendance_source"]
    out["churches.csv"] = to_csv(rows, cols)
    feats = []
    for r, c in zip(rows, d["churches"]):
        if c.get("la") is None or c.get("lo") is None:
            continue
        props = {k: v for k, v in r.items() if k not in ("lat", "lon")}
        feats.append({"type": "Feature", "geometry": {"type": "Point", "coordinates": [c["lo"], c["la"]]},
                      "properties": props})
    out["churches.geojson"] = json.dumps({"type": "FeatureCollection", "features": feats},
                                         ensure_ascii=False, separators=(",", ":")) + "\n"
    for key in ("excluded", "seminaries", "schools", "units", "other", "camps"):
        out[f"{key}.csv"] = plain_csv(d[key])
    return out


def main():
    out = build()
    if "--check" in sys.argv:
        stale = [n for n, s in out.items()
                 if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != s]
        if stale:
            print("exports/ out of date, run scripts/build.py:", ", ".join(stale))
            sys.exit(1)
        print(f"exports/ up to date ({len(out)} files)")
        return
    OUT.mkdir(exist_ok=True)
    for n, s in out.items():
        (OUT / n).write_text(s, encoding="utf-8")
        print("wrote", OUT.relative_to(ROOT) / n)


if __name__ == "__main__":
    main()
