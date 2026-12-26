#!/usr/bin/env python3
"""Look up every church address in data.json on the Address Lookup Service (ALS).

ALS is the Hong Kong Government's address-lookup API (Office of the Government
Chief Information Officer / Lands Department; terms: data.gov.hk). For each
church with an address it keeps the best candidate: its score, latitude,
longitude and the matched address, and also the first ALS result in full so
the fields can be re-read later. Writes data/sources/als_lookup.json:
  {"source": ..., "retrieved": "YYYY-MM-DD", "results": {id: {...} | null}}
Second pass: where the best candidate fails the acceptance test in
scripts/hk_address.py (same street and street number, or same building),
the address is looked up again with shorter queries (street and number only;
building name only), and up to five candidates of each are kept under
"retry", so scripts/apply_als.py can pick a verified one offline.
The file is only rewritten when a result changes. Resumable: addresses
already looked up (same id, same address) are kept, and the run stops and
saves after DEADLINE_S, so the next run carries on. Runs in GitHub Actions
(needs the internet). Standard library only.
"""
import concurrent.futures
import copy
import datetime
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hk_address import simple_queries, verify  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "sources" / "als_lookup.json"
API = "https://www.als.gov.hk/lookup"
WORKERS = 6
DEADLINE_S = 25 * 60
HDR = {"Accept": "application/json", "Accept-Language": "zh-Hant,en", "User-Agent": "churchmaps.org/hk (GitHub Actions)"}


def log(*a):
    print(*a, flush=True)


def get(q, tries=3, n=3):
    url = API + "?" + urllib.parse.urlencode({"q": q, "n": n})
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            if k == tries - 1:
                log(f"  failed: {q[:40]} ({e})")
                return None
            time.sleep(2 ** k)


def find(obj, key):
    """First value of `key` anywhere inside a nested JSON object."""
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        obj = list(obj.values())
    if isinstance(obj, list):
        for v in obj:
            r = find(v, key)
            if r is not None:
                return r
    return None


def best(resp):
    cands = (resp or {}).get("SuggestedAddress") or []
    if not cands:
        return None
    c = cands[0]
    geo = find(c, "GeospatialInformation")
    if isinstance(geo, list):
        geo = geo[0] if geo else None
    geo = geo or {}

    def num(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None
    return {"score": num(find(c, "Score")),
            "lat": num(geo.get("Latitude")), "lon": num(geo.get("Longitude")),
            "northing": num(geo.get("Northing")), "easting": num(geo.get("Easting")),
            "building_zh": find(c, "BuildingName") if isinstance(find(c, "BuildingName"), str) else None,
            "raw": c}


def compact(c):
    geo = find(c, "GeospatialInformation")
    if isinstance(geo, list):
        geo = geo[0] if geo else None
    geo = geo or {}
    try:
        chi = c["Address"]["PremisesAddress"]["ChiPremisesAddress"]
    except (KeyError, TypeError):
        chi = None

    def num(v):
        try:
            return float(v)
        except (TypeError, ValueError):
            return None
    return {"score": num(find(c, "Score")), "lat": num(geo.get("Latitude")), "lon": num(geo.get("Longitude")),
            "chi": chi}


def retries(res, todo, start):
    """Second pass: shorter queries for addresses whose best match is not verified."""
    jobs = []
    for cid, addr in todo:
        r = res.get(cid)
        if not r or verify(addr, r["raw"]):
            continue
        have = {x["query"] for x in r.get("retry", [])}
        for q in simple_queries(addr):
            if q not in have:
                jobs.append((cid, q))
    log(f"second pass: {len(jobs)} shorter queries")
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        futs = {pool.submit(get, q, 3, 5): (cid, q) for cid, q in jobs}
        for f in concurrent.futures.as_completed(futs):
            cid, q = futs[f]
            resp = f.result()
            if resp is None:
                continue
            cands = [compact(c) for c in (resp.get("SuggestedAddress") or [])]
            res[cid].setdefault("retry", []).append({"query": q, "cands": cands})
            if time.time() - start > DEADLINE_S:
                log("time limit reached in the second pass")
                for g in futs:
                    g.cancel()
                break
    for r in res.values():
        if r and r.get("retry"):
            r["retry"].sort(key=lambda x: x["query"])


def main():
    start = time.time()
    data = json.loads((ROOT / "data.json").read_text(encoding="utf-8"))
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    prev = old.get("results", {})
    todo = [(c["i"], c["a"].strip()) for c in data["churches"] if (c.get("a") or "").strip()]
    res = {cid: copy.deepcopy(prev[cid]) for cid, addr in todo if cid in prev and (prev[cid] or {}).get("query", addr) == addr
           and prev[cid] is not None}
    left = [(cid, addr) for cid, addr in todo if cid not in res]
    log(f"{len(todo)} church addresses; {len(res)} kept from the last run; {len(left)} to look up")
    failed = done = 0
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        futs = {}
        for cid, addr in left:
            futs[pool.submit(get, addr)] = (cid, addr)
        for f in concurrent.futures.as_completed(futs):
            cid, addr = futs[f]
            r = f.result()
            if r is None:
                failed += 1
                continue
            b = best(r)
            res[cid] = None if b is None else {"query": addr, **b}
            done += 1
            if done % 100 == 0:
                log(f"  {done} looked up, {failed} failed, {round(time.time() - start)} s")
            if time.time() - start > DEADLINE_S:
                log("time limit reached: saving what is done; the next run carries on")
                for g in futs:
                    g.cancel()
                break
    retries(res, todo, start)
    res = dict(sorted(res.items()))
    if prev == res:
        log("no change")
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({
        "source": "https://www.als.gov.hk (Address Lookup Service, HKSAR Government; terms of use at data.gov.hk)",
        "retrieved": datetime.date.today().isoformat(),
        "complete": len(res) == len(todo),
        "results": res}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    ok = [v for v in res.values() if v and v["lat"] is not None]
    log(f"wrote {OUT.relative_to(ROOT)}: {len(res)} of {len(todo)} looked up, {len(ok)} with coordinates, "
        f"{failed} failed this run")
    if done == 0 and failed:
        sys.exit("every lookup failed: is the ALS reachable from here?")


if __name__ == "__main__":
    main()
