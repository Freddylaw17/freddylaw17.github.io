#!/usr/bin/env python3
"""Check that every file the page loads exists: data files, base-map
tiles listed in bm.json, and 3D tile bundles listed in t3d/index.json."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
need = ["index.html", "sg9hk.js", "thumb.jpg", "bm.json", "t3d/index.json"] + [
    f + ".json" for f in ("data", "d18", "dcca", "mtr", "tpu", "ext", "denom", "grow", "est")]
for layers in json.loads((ROOT / "bm.json").read_text()).values():
    need += [t["f"] for t in layers]
for bundles in json.loads((ROOT / "t3d/index.json").read_text()).values():
    if isinstance(bundles, dict):
        need += ["t3d/" + v + ".json" for v in bundles.values()]
missing = sorted({p for p in need if not (ROOT / p).is_file()})
used = {p for p in need if p.startswith(("bm/", "t3d/"))}
unused = sorted(str(p.relative_to(ROOT)) for d in ("bm", "t3d") for p in (ROOT / d).iterdir()
                if str(p.relative_to(ROOT)) not in used and p.name != "index.json")
print(f"{len(set(need))} referenced files, {len(missing)} missing, {len(unused)} unreferenced")
for p in missing:
    print("missing:", p)
for p in unused:
    print("unreferenced:", p)
sys.exit(1 if missing else 0)
