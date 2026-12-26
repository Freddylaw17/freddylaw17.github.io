# Hong Kong 1500 Churches and Community Data 香港 1500 間教會與社區數據

> This folder is `hk/` of [Freddylaw17/churchmaps](https://github.com/Freddylaw17/churchmaps) since 26 Dec 2026. It was the repository [Freddylaw17/hk](https://github.com/Freddylaw17/hk), which keeps the earlier history. Run every command below from inside this folder.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25258060.svg)](https://doi.org/10.5281/zenodo.25258060)

An interactive map of 1,555 church congregations in Hong Kong (1,501 Protestant,
51 Catholic, 3 Orthodox), set against census, poverty, housing, school,
social-service and transport data for the 18 districts.

互動地圖，收錄全港 1,555 個堂會（基督新教 1,501、天主教 51、東正教 3），並配合
十八區的人口普查、貧窮、房屋、學校、社福及交通數據。

**Live map 網上地圖:** https://churchmaps.org/hk/

## Research and citations

[Copy a citation, download the area table or report a correction](https://churchmaps.org/research/#hk).
For a live map, include the access date and the settings you used. For an area
table, cite the matching revision and edition. Check the rights on each file before archiving. Exclude the base-map images and terrain tiles from the district-count archive.

分區表與整個資料庫的引用範圍不同。分區表不包括底圖、地形圖塊或堂會聯絡資料。

The map and an aggregate-only deposit are separate research outputs.
Do not use a whole-repository release to publish an area table.
See the [archive checklist](https://github.com/Freddylaw17/freddylaw17.github.io/tree/main/research).

## What is here 內容

| Path | Contents |
|---|---|
| `index.html`, `sg9hk.js` | The map page (no build step) 地圖網頁 |
| `data.json` | Churches, schools, social-service units, seminaries, camps, other religions, district statistics and method notes 主要數據 |
| `d18.json`, `dcca.json`, `tpu.json` | District, constituency and TPU boundaries and statistics 分區界線及統計 |
| `mtr.json`, `ext.json`, `denom.json`, `grow.json`, `est.json` | Railway, planned housing, denominations, growth and estimates |
| `church_*_audit.csv` | Audit trails for attendance, founding years and names/denominations 查核紀錄 |
| `exports/` | Generated CSV and GeoJSON for reuse 可供重用的 CSV 及 GeoJSON |
| `bm/`, `t3d/` | Saved base-map and 3D tiles 已保存的底圖及立體圖塊 |
| `data/review/hk_shared_points.csv` | Churches that share exactly one map point, grouped and classed for review 同一座標的教會（待查） |
| `scripts/` | Build and validation scripts 建置及檢查程式 |

### Fields in `exports/churches.csv`

`id` (HKCRM directory number), `name_zh`, `name_en`, `tradition` (P Protestant,
C Catholic, O Orthodox), `family`, `denomination`, `district`, `address`,
`district_listed` (the directory's district, where it differs from the
official one), `phone`, `website`, `website_status` (active / live / down / parked / none / na,
checked Nov 2026), `languages`, `language_basis` (d default, n from name,
m published by parish), `venue_type`, `lat`, `lon`, `geocode_quality`
(ok, fixed_district, district_mismatch, none, `src:ALS verified (...)`, or the
source of a manual pin),
`tpu`, `dcca`, `ird_s88_status` (n own name, p parent body, x not found),
`sources`, `source_url`, `verified_date`, `nearest_mtr_*`, `founded_year`,
`founded_source`, `attendance`, `attendance_source`.

99 congregations have no coordinates (`geocode_quality = none`) and are not in
`churches.geojson`.

## District pages 分區頁

`district/` holds one static page per district plus a ranking page
(https://churchmaps.org/hk/district/), built by `scripts/build_area_pages.py` from
`data.json`. Churches per 10,000 people uses the same formula as the map's district
layer: churches whose address is in the district ÷ 2025 population × 10,000. Rebuild
after any change to `data.json`.

## Checks 檢查

```sh
python3 scripts/build.py --check                 # exports/ matches data.json
python3 scripts/validate.py                      # ids, fields, points, flags, meta counts
python3 scripts/check_assets.py                  # every file the page loads exists
python3 scripts/review_shared_points.py --check  # the shared-points review list is current
python3 scripts/apply_als.py --check             # the Address Lookup Service fixes are applied
python3 scripts/build_area_pages.py --check      # district/ pages match data.json
```

`validate.py` tests each church point against the district polygons in
`d18.json`. 2 points fall in a neighbouring district; both are marked
`district_mismatch` in the data and listed in `data/known_issues.json`. The
flag must agree both ways: a new mismatch fails, and so does a flag on a point
that lies inside its district. It also checks that the Research page figures
that can be recounted from the records equal the counts: `meta.ird` (859 on the
s88 list, 456 through their parent body, 240 not found) and the churches per
district in `meta.coverage`. Other `meta` figures come from outside sources or
from analyses not in this repository, and are not checked.

**Page check 頁面檢查.** `node tests/page_check.js` opens the page in a real
browser (Playwright, Chromium), on a phone and a desktop screen, with a
slowed-down processor and a slow line. It fails if the page throws a JavaScript
error, if the areas or church points on the map do not match `dcca.json` and
`data.json`, if the layout shift (CLS) is over 0.1, or if the tabs, search,
church card, Compare, About or saved-view link stop working. It also checks that
`vendor/leaflet-1.9.4.js` is the published file. GitHub Actions runs it on every
push. To run it yourself: `npm install --no-save playwright`, then
`npx playwright install chromium`.

**Phone layout and accessibility.** `node tests/phone_a11y_check.js` serves the
page at /hk/ as churchmaps.org does and opens it on 360 and 390 px phones and a
1366 px laptop, with web fonts blocked (the worst case). It fails if the page is
wider than the phone or scrolls sideways, if a header, tab or map button has its
text cut off or sits off screen, if there is no visible "ChurchMaps" link to the
home page, if axe-core finds any WCAG 2.2 A or AA problem, or if the Google Fonts
stylesheet blocks the first paint. These are the same rules as the city maps in
the main churchmaps.org repository (24 Dec 2026). GitHub Actions runs it on every
push (`.github/workflows/check-phone-a11y.yml`). To run it yourself:
`npm install --no-save playwright axe-core`, then `npx playwright install chromium`.

**Shared map points 同一座標.** 344 churches share 130 exact points.
`scripts/review_shared_points.py` compares their addresses and classes each group:

| Class | Groups | Churches | Meaning |
|---|---|---|---|
| `same_building` | 118 | 319 | Same building or street number; only the floor or unit differs. Expected. |
| `different_address` | 11 | 23 | Another building or street number: at least one point is probably wrong. **Check these.** |
| `missing_address` | 1 | 2 | No address to compare. |

A hand check (before the Address Lookup Service fixes) found 30 of 30 sampled
`same_building` groups right, and 1 of the then 18 `different_address` groups
arguable (two wings of one shopping centre).

**Address Lookup Service check 地址核對.** The points were first geocoded with
the Government's Address Lookup Service (ALS), so a fresh ALS lookup alone
cannot confirm them. The test used instead is whether the ALS match has the
same street and street number as the church's address (or, with no number, the
same building), as `scripts/hk_address.py` defines.

1. `scripts/fetch/als.py` runs in GitHub Actions (`.github/workflows/fetch-sources.yml`,
   monthly and on demand) and saves every address's ALS answer, with the date,
   in `data/sources/als_lookup.json`. Where the best match fails the test, it
   also tries shorter queries (street and number; area and building).
2. `scripts/apply_als.py` then changes `data.json` offline:
   - **40 points moved** to the verified ALS point (37 street-number matches,
     3 building matches; one church had no point before). A point moves only
     when the ALS district, the district polygon at the new point and the
     listed district agree. Building matches must name the building itself
     (not only its estate or village) and are capped at 1 km, because block
     names such as 福安樓 recur across Hong Kong. TPU, DCCA and nearest MTR
     station are recomputed. Log: `data/review/hk_point_moves.csv`.
   - **20 district labels** set to the official district where the ALS district
     and the polygon agree against the directory (for example 新蒲崗 listed as
     觀塘區, officially 黃大仙區). The directory's label is kept in
     `district_listed`. Log: `data/review/hk_district_relabels.csv`.
   - Points corrected by hand are never moved; 15 lie more than 300 m from a
     verified ALS point and are listed for review.
   - **128 points** have no ALS candidate that passes the test
     (`data/review/hk_unverified_points.csv`, to check by hand).

Result: of the 981 points with a street-number ALS match, 965 (98.4%) now lie
within 50 m of it, up from 928 of 980 (94.7%); `different_address` shared-point
groups fell from 18 to 11 and district mismatches from 22 to 2. Not recounted:
the per-constituency (`dcca.json`) and per-TPU (`tpu.json`) church counts and
`meta.coverage` columns other than churches per district.

## Brand look 品牌外觀

Every page carries the ChurchMaps brand look (Marine 1.2), applied by `scripts/brand_look.py`:
the shared site header and fonts on the content pages, and a Marine masthead with the ChurchMaps
mark on the map page. The map's colour ramp, legend wording and dark theme are not changed by it.

- `scripts/build_area_pages.py` applies it to every page it writes. After editing any other page
  by hand, run `python3 scripts/brand_look.py`; `--check` fails in CI if a page lacks it.
- `scripts/brand/header.snippet` and `scripts/brand/fonts.snippet` are copies of the files in
  `brand/` of the main repository (freddylaw17.github.io). When the header changes there, copy
  them here again and re-run the script. The stylesheet `/brand/brand.css` is served by the main
  repository, so opening a content page from this folder alone shows it without that stylesheet.

## Reporting a correction 回報更正

Each church card has a **Suggest a correction 回報更正或補充資料** link. It opens a
short [Google Form](https://docs.google.com/forms/d/e/1FAIpQLSdaLDKCJtkuvz92Xxd69RItHqAGXkJtExk556lm7zQhsX7q_A/viewform) with the map, church ID and name filled in; no sign-in
is needed. Corrections are checked against a source before the data changes.
每張教會卡都有「回報更正」連結，會開啟已填好地圖、教會編號及名稱的 Google 表格，毋須登入。
資料會先與來源核實，才作修改。

## Run locally 本機執行

```sh
python3 -m http.server
# open http://localhost:8000/
```

## Licences 授權

- Code: [MIT](LICENSE)
- Data: [ODbL 1.0](data/LICENSE.md), because part of it comes from OpenStreetMap
- Base-map images in `bm/`: © Lands Department HKSAR, not covered by these
  licences
- Sources and required credits: [NOTICE.md](NOTICE.md)

Corrections are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md).
歡迎指正，請參閱 CONTRIBUTING.md。
