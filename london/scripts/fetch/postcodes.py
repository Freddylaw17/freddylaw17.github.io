#!/usr/bin/env python3
"""Look up every full postcode in data/churches.json on postcodes.io.

postcodes.io serves the ONS Postcode Directory (Open Government Licence;
contains Royal Mail and OS data). Writes data/sources/postcodes_io.json:
  {"source": ..., "retrieved": "YYYY-MM-DD", "results": {postcode: {...} | null}}
Each result keeps the postcode's centre (lat, lon), its borough and ward
(names and GSS codes) and whether the postcode is terminated.
The file is only rewritten when a result changes, so monthly runs that find
nothing new make no commit. Runs in GitHub Actions (needs the internet).
Standard library only.
"""
import datetime
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "sources" / "postcodes_io.json"
API = "https://api.postcodes.io"
FULL = re.compile(r"^[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}$")
UA = {"User-Agent": "churchmaps.org/london (GitHub Actions)", "Content-Type": "application/json"}


def call(url, body=None, tries=4):
    for k in range(tries):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode() if body else None, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if k == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if k == tries - 1:
                raise
        time.sleep(2 ** k)


def keep(r, terminated=False):
    c = r.get("codes") or {}
    return {"lat": r.get("latitude"), "lon": r.get("longitude"), "terminated": terminated,
            "borough": r.get("admin_district"), "borough_code": c.get("admin_district"),
            "ward": r.get("admin_ward"), "ward_code": c.get("admin_ward")}


def main():
    churches = json.loads((ROOT / "data" / "churches.json").read_text(encoding="utf-8"))
    pcs = sorted({re.sub(r"\s+", " ", (d.get("postcode") or "").upper().strip())
                  for d in churches if FULL.match((d.get("postcode") or "").upper().strip())})
    print(f"{len(pcs)} distinct full postcodes")
    res = {}
    for i in range(0, len(pcs), 100):
        batch = pcs[i:i + 100]
        out = call(f"{API}/postcodes", {"postcodes": batch})
        for item in out["result"]:
            res[item["query"]] = keep(item["result"]) if item["result"] else None
        time.sleep(0.2)
    missing = [p for p, v in res.items() if v is None]
    print(f"{len(missing)} not current; trying terminated postcodes")
    for p in missing:
        t = call(f"{API}/terminated_postcodes/{urllib.parse.quote(p)}")
        if t and t.get("result"):
            r = t["result"]
            res[p] = {"lat": r.get("latitude"), "lon": r.get("longitude"), "terminated": True,
                      "borough": None, "borough_code": None, "ward": None, "ward_code": None}
        time.sleep(0.1)
    res = dict(sorted(res.items()))
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    if old.get("results") == res:
        print("no change")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "source": "https://api.postcodes.io (ONS Postcode Directory; Open Government Licence v3.0; "
                  "contains Royal Mail data, OS data and ONS data, Crown copyright and database right)",
        "retrieved": datetime.date.today().isoformat(),
        "results": res}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    found = sum(v is not None for v in res.values())
    print(f"wrote {OUT.relative_to(ROOT)}: {found} of {len(res)} found "
          f"({sum(1 for v in res.values() if v and v['terminated'])} terminated)")
    if found < 0.9 * len(res):
        sys.exit("fewer than 90% found: check the API before trusting this file")


if __name__ == "__main__":
    main()
