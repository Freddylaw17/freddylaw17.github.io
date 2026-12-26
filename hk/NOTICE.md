# Sources and attribution 資料來源及鳴謝

The map's "Method 方法" tab explains how each source was used, with dates and
caveats. Data were compiled on 25 November 2026 and partly re-checked on
8 December 2026.

## Churches 教會

| Source | What was used | Terms |
|---|---|---|
| [HKCRM church directory 香港教會更新運動教會名錄](https://www.hkchurch.org) | 1,480 congregations: names, addresses, phones, websites, denominations; 2024 congregation and membership totals | Facts from a public directory; each record keeps its directory link (`source_url`). |
| Wikipedia 維基百科 | Cross-checks and details for 753 records; Catholic parishes with the diocese | Facts only; no article text is copied. Wikipedia text is CC BY-SA 4.0. |
| Catholic Diocese of Hong Kong 天主教香港教區 | 51 parishes and chapels | Facts from a public directory. |
| [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors | 156 records: locations and other religions' places of worship | ODbL 1.0. © OpenStreetMap contributors. |
| Church websites | Founding years, attendance figures, languages; one link per value | Facts, each with its source link. |
| Inland Revenue Department 稅務局, section 88 list | Whether a church is a tax-exempt charity | Hong Kong Government public information. |

## Community data 社區數據

| Source | What was used | Terms |
|---|---|---|
| Census and Statistics Department 政府統計處: 2021 Population Census, Table 110-06811 (2001–2025), Poverty Situation Report 2020 | District and constituency statistics | Hong Kong Government open data ([DATA.GOV.HK terms](https://data.gov.hk/en/terms-and-conditions)). |
| Home Affairs Department / Electoral Affairs Commission 民政事務總署／選舉管理委員會 | District and constituency boundaries (`d18.json`, `dcca.json`) | DATA.GOV.HK terms. |
| Planning Department 規劃署: Projections of Population Distribution 2023–2031 | Population projections by district and TPU (`tpu.json`) | DATA.GOV.HK terms. |
| Education Bureau 教育局 | School locations and religion field (1,034 schools) | DATA.GOV.HK terms. |
| Social Welfare Department 社會福利署 | Service-unit lists (368 church-related units) | DATA.GOV.HK terms. |
| Housing Authority, Housing Society, Development Bureau via CSDI 空間數據共享平台 | Planned housing sites (`ext.json`) | CSDI / DATA.GOV.HK terms. |
| Office of the Government Chief Information Officer 政府資訊科技總監辦公室: [Address Lookup Service 地址查詢服務](https://www.als.gov.hk) | Checking and correcting church points and districts (`data/sources/als_lookup.json`, retrieved December 2026) | DATA.GOV.HK terms. |
| MTR Corporation 港鐵 | Lines and stations (`mtr.json`) | As published on DATA.GOV.HK. |
| [Pew Research Center](https://www.pewresearch.org/religion/2024/06/17/religious-landscape-and-change-in-east-asia/) (2024) | Survey figures quoted on the Findings tab | Quoted with citation. |

## Map tiles stored in this repository 本倉庫內的地圖圖塊

| Files | Source | Terms |
|---|---|---|
| `bm/*.jpg` (52 images, z12 and z14; street map in English and Chinese, imagery with and without labels; saved 25 Nov 2026) | Lands Department, HKSAR 地政總署, via the Hong Kong map API | **Map © Lands Department HKSAR 地政總署.** These images are not covered by this repository's licences. Their redistribution terms have **not yet been confirmed** against the Lands Department / CSDI terms of use; check them before reusing the images. |
| `t3d/vt*.json` | [OpenFreeMap](https://openfreemap.org), built from OpenStreetMap | ODbL 1.0. © OpenStreetMap contributors · OpenFreeMap. |
| `t3d/dem*.json` | Mapzen / AWS Terrain Tiles (terrarium encoding) | Open data with attribution; the underlying sources include SRTM and other public elevation data. Credit "Terrain: Mapzen / AWS Terrain Tiles". |

## Loaded live, not stored here

| Source | Terms |
|---|---|
| [Leaflet](https://leafletjs.com) 1.9.4 (cdnjs) | BSD-2-Clause |
| [MapLibre GL JS](https://maplibre.org) 4.7.1 (cdnjs) | BSD-3-Clause |
| Google Fonts: Bricolage Grotesque, Public Sans, IBM Plex Mono, Noto Sans TC | SIL Open Font License 1.1 |
