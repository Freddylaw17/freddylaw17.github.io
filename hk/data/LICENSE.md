# Data licence: Open Database License (ODbL) 1.0

The database files the map loads from the repository root (`data.json`,
`d18.json`, `dcca.json`, `tpu.json`, `mtr.json`, `ext.json`, `denom.json`,
`grow.json`, `est.json`, `bm.json`, the three `church_*_audit.csv` files and
the vector tiles in `t3d/vt*.json`), and the files generated from them in
`exports/`, are made available under the
[Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/).
The individual contents are under the
[Database Contents License (DbCL) 1.0](https://opendatacommons.org/licenses/dbcl/1-0/).

You may copy, share, adapt and build on the data, including commercially, if you:

- **Attribute:** credit "Hong Kong 1500 Churches and Community Data, by Freddy
  Law" with a link to https://github.com/Freddylaw17/hk, and
  keep the source notices in [`../NOTICE.md`](../NOTICE.md);
- **Share alike:** offer any adapted database you use publicly under the ODbL;
- **Keep it open:** do not add technical restrictions without also offering an
  unrestricted copy.

## Why ODbL

156 church records use OpenStreetMap data, and the 3D view's vector tiles
(`t3d/vt*.json`, from OpenFreeMap) are OpenStreetMap data. Both are under the
ODbL, so a database built with them must stay under the ODbL when shared.

## Not covered by this licence

- **Base-map images in `bm/`** are © Lands Department, HKSAR. They are not
  licensed by this repository; see `NOTICE.md`.
- **Terrain tiles in `t3d/dem*.json`** come from Mapzen / AWS Terrain Tiles
  and keep their own attribution terms; see `NOTICE.md`.

The code (HTML, JavaScript, Python) is under the MIT licence in
[`../LICENSE`](../LICENSE).
