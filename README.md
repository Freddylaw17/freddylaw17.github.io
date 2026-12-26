# churchmaps.org

Home page for [churchmaps.org](https://churchmaps.org/). The London, Hong Kong and Shenzhen maps
are folders here:

- London: `london/` → https://churchmaps.org/london/
- Hong Kong: `hk/` → https://churchmaps.org/hk/

London and Hong Kong moved in from their own repositories ([Freddylaw17/london](https://github.com/Freddylaw17/london),
[Freddylaw17/hk](https://github.com/Freddylaw17/hk)) on 26 Dec 2026, when this repository was renamed `churchmaps`: only a
repository named `<user>.github.io` lends its domain to other repositories, so their pages stopped being served. Each folder
keeps its own README, scripts and tests; run them from inside the folder. Their checks are `check-london.yml` and
`check-hk.yml`, their monthly source fetches `fetch-london.yml` and `fetch-hk.yml`. History before the move, and the Zenodo
records, stay with the old repositories.
- Shenzhen: `shenzhen/` in this repository → https://churchmaps.org/shenzhen/
- New York: `nyc/` in this repository → https://churchmaps.org/nyc/. Versions 1.1 to 1.4 (15–16 Dec 2026) and the 22 Dec legend and usage-count changes were made here, not in [Freddylaw17/nyc](https://github.com/Freddylaw17/nyc), whose `index.html` is still version 1.0. Do not copy that file over `nyc/index.html` until the two are brought back together.
- Toronto: `toronto/` in this repository → https://churchmaps.org/toronto/ (City of Toronto, 158 neighbourhoods, English only). Built by scripts kept outside the repository; the page embeds its data.
- Vienna: `vienna/` in this repository → https://churchmaps.org/vienna/ (English) and https://churchmaps.org/vienna/de/ (German). City of Vienna, 23 districts and 250 Zählbezirke, 471 mainstream churches; checked by `tests/vienna_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Auckland: `auckland/` in this repository → https://churchmaps.org/auckland/ (English only). Auckland Region, 21 local boards and 626 statistical areas (SA2), 1,484 mainstream churches; checked by `tests/parity_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Dublin: `dublin/` in this repository → https://churchmaps.org/dublin/ (English only). County Dublin, 4 local authorities and 322 electoral divisions, 388 mainstream churches; checked by `tests/parity_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Johannesburg: `johannesburg/` in this repository → https://churchmaps.org/johannesburg/ (English only). City of Johannesburg, 135 wards (2016) in 9 parts of the city, 1,330 mainstream churches: Catholic Archdiocese and GKSA church lists, OpenStreetMap and Overture Maps business listings, denomination or network read from list, tag, website or name; ward figures from Census 2011 (Census 2022 is not published by ward), 2022 residents estimated from the Kontur grid; checked by `tests/parity_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Taipei: `taipei/` in this repository → https://churchmaps.org/taipei/ (English) and https://churchmaps.org/taipei/zh/ (Traditional Chinese). Taipei City and New Taipei City, 41 districts and 1,495 villages (li), 1,219 mainstream churches; checked by `tests/taipei_check.js`. Built by scripts kept outside the repository; data in `taipei/d.js` and `taipei/data/`.
- Manila: `manila/` in this repository → https://churchmaps.org/manila/ (English only). Metro Manila (National Capital Region), 1,710 barangays, 3,669 churches: Catholic parishes from GCatholic diocesan lists, other churches from OpenStreetMap and Overture Maps with denomination or network read from name, tag or website; non-Trinitarian and non-mainstream bodies (Iglesia ni Cristo, Ang Dating Daan, Kingdom of Jesus Christ and others) left out; addresses of online listings never shown. Checked by `tests/manila_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Nairobi: `nairobi/` in this repository → https://churchmaps.org/nairobi/ (English) and https://churchmaps.org/nairobi/sw/ (Kiswahili). Nairobi City County, 17 constituencies and 85 wards, 2,400 churches (114 without a map pin): Catholic churches from GCatholic (Archdiocese of Nairobi), other churches from OpenStreetMap and Overture Maps with denomination read from name, OpenStreetMap tag or website; non-Trinitarian and non-mainstream bodies left out, Seventh-day Adventists and New Apostolic kept. Ward residents are 2019 census sub-county totals shared out by 2009 ward counts and WorldPop. The language button keeps filters and map view (`#mv=`). Checked by `tests/nairobi_check.js`. Built by scripts kept outside the repository; data in `nairobi/d.js` and `nairobi/data/`.
- Santiago: `santiago/` in this repository → https://churchmaps.org/santiago/ (English) and https://churchmaps.org/santiago/es/ (Spanish). Gran Santiago as INE defines the urban area for the 2024 census: 1,660 census zones in parts of 39 comunas, 6,255,650 residents (INE Censo 2024, CC BY-SA 4.0, via the Esri Chile open service). 1,832 mainstream churches: Archdiocese of Santiago parish directory, GCatholic lists (Santiago, San Bernardo, Melipilla), OpenStreetMap and Overture Maps business listings (1,073 listing-only, addresses never shown); denomination read from name, OpenStreetMap tag or website; non-mainstream bodies (Jehovah’s Witnesses, Latter-day Saints, Oneness Pentecostal, UCKG, Luz del Mundo, New Apostolic, ICOC, Christadelphians) left out, Seventh-day Adventists kept. Gap Index = fewer years of schooling, residents 15+ with no religion (census estimate), residents per church in a 15-minute walk (detour 1.294 → 927 m); no growth part (2017 zones do not match). Checked by `tests/parity_check.js` (`ONLY=santiago,santiago_es`). Built by scripts kept outside the repository; data in `santiago/d.js` and `santiago/data/`.
- Bogotá: `bogota/` in this repository → https://churchmaps.org/bogota/ (English) and https://churchmaps.org/bogota/es/ (Spanish). Capital District, 20 localidades and 1,230 Catastro cadastral sectors, 7,149,480 residents (DANE Census 2018, people counted), 1,638 mainstream churches: Archdiocese of Bogotá parish directory, District register of religious organisations and IDECA place names, OpenStreetMap and Overture Maps business listings (1,003 listing-only, addresses never shown); denomination read from name, register, OpenStreetMap tag or website; Catholic diocese by territory; non-mainstream bodies left out, Seventh-day Adventists kept. Gap Index = homes in strata 1–2, residents per church in a 15-minute walk, growth in built floor area 2018–26 (Catastro). Checked by `tests/parity_check.js` (run one city with `ONLY=bogota,bogota_es`). Built by scripts kept outside the repository; data in `bogota/d.js` and `bogota/data/`.
- Lima: `lima/` in this repository → https://churchmaps.org/lima/ (English) and https://churchmaps.org/lima/es/ (Spanish). Lima Metropolitana (43 districts of the Province of Lima) and Callao (7 districts), 2,728 small areas (Kontur H3 hexagons cut by district boundaries, 2,160 with residents), 11,235,987 residents (INEI Census 2025, shared out inside districts by the Kontur grid). 2,586 mainstream churches: Catholic parish lists (Archdiocese of Lima finder, Diocese of Lurín, GCatholic), OpenStreetMap and Overture listings; Gap Index = district poverty 2018 + residents per church in a 15-minute walk + district growth 2017–2025. Checked by `tests/parity_check.js` (`limaCheck`, `ONLY=lima,lima_es`).
- Buenos Aires: `buenos-aires/` in this repository → https://churchmaps.org/buenos-aires/ (English) and https://churchmaps.org/buenos-aires/es/ (Spanish). Greater Buenos Aires: the City (15 comunas) and the 24 surrounding partidos, 1,376 INDEC census tracts (fracciones), 13,971,005 residents (Census 2022), 2,998 mainstream churches: Catholic parishes from GCatholic diocesan lists and the Secretaría de Culto parish register, other churches from OpenStreetMap and Overture Maps with denomination read from name, OpenStreetMap tag or website; non-mainstream bodies left out, Seventh-day Adventists kept, Catholic chapels not counted. Gap Index = IPMH household deprivation, residents per church in a 15-minute walk, growth 2010–22 by partido/comuna. Checked by `tests/parity_check.js`. Built by scripts kept outside the repository; data in `buenos-aires/d.js` and `buenos-aires/data/`.
- Cairo: `cairo/` in this repository → https://churchmaps.org/cairo/ (English) and https://churchmaps.org/cairo/ar/ (Arabic, right-to-left). Greater Cairo: Cairo Governorate, the urban qisms of Giza and the southern edge of Qalyubia, 64 districts (qism) and 445 shiakhas (CAPMAS units via OCHA), 20,243,306 residents (WorldPop 2025 estimate), 424 churches from OpenStreetMap and Overture Maps business listings, denomination read from name, tag or saint dedication (most Coptic Orthodox and Protestant churches are not yet listed, stated on the page). Only public church buildings: no house or unlicensed gatherings, no contacts, no flat or floor addresses; Jehovah's Witnesses and Latter-day Saints left out, Seventh-day Adventists kept. Gap Index = residents per church in a 15-minute walk, Meta Relative Wealth Index, growth 2020–25 (WorldPop). Checked by `tests/cairo_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Ho Chi Minh City: `ho-chi-minh-city/` in this repository → https://churchmaps.org/ho-chi-minh-city/ (English only, with Vietnamese church names; a Vietnamese page needs a native-speaker review). The city as enlarged on 1 July 2025 (former Ho Chi Minh City, Bình Dương and Bà Rịa–Vũng Tàu): 168 wards, communes and the Côn Đảo special zone (OpenStreetMap admin level 6; Xã Hưng Long reconstructed as the gap between its neighbours). 14,002,598 residents = official total for 31 Dec 2024, shared out by WorldPop 2025. 476 churches: Catholic parishes from GCatholic (Archdiocese of HCMC, Dioceses of Bà Rịa, Phú Cường, Xuân Lộc) plus OpenStreetMap and Overture Maps; Protestant churches only as OpenStreetMap church buildings or listings named for a recognised body (ECVN (South), Grace Baptist, Mennonite, Presbyterian, Methodist, Pentecostal, SDA); meeting points, private homes and non-mainstream bodies never shown; no contacts and no listing addresses. Two-part Church Presence Gap Index (residents per church in a 15-minute walk, growth 2020–25). Checked by `tests/ho_chi_minh_city_check.js`. Built by scripts kept outside the repository (project files `ho-chi-minh-city-church-map/`); the page embeds its data.
- Yangon: `yangon/` in this repository → https://churchmaps.org/yangon/ (English only; a Burmese version needs a native-speaker review). Yangon City, the 33 townships of the YCDC area (MIMU/OCHA 2024 boundaries), in 655 areas: 634 wards mapped on OpenStreetMap (via Overture divisions) and 21 township remainders. 6,403,809 residents = Department of Population 2023 township projection from the 2014 census (OCHA COD-PS), shared out by WorldPop 2025. 124 churches of established denominations from OpenStreetMap and Overture Maps, each checked by hand with family and church body; independent congregations, house churches, offices, seminaries and non-mainstream bodies left out, Seventh-day Adventists kept; no contacts or street addresses. No Church Presence Gap Index (the list is too incomplete). Checked by `tests/yangon_check.js`. Built by scripts kept outside the repository (project files `yangon-church-map/`); the page embeds its data.
- Baghdad: `baghdad/` in this repository → https://churchmaps.org/baghdad/ (English only; an Arabic version needs a native-speaker review). City of Baghdad (Amanat Baghdad, OpenStreetMap boundary): 517 areas, 503 numbered mahallas drawn on OpenStreetMap plus the rest of each quarter or subdistrict where none is drawn, in 7 OpenStreetMap districts; 7,245,597 residents (WorldPop 2025 estimate). 58 public church buildings of recognised churches from OpenStreetMap (HOT export) and Overture Maps, each checked by hand; denomination mostly from the Arabic Wikipedia list of Baghdad's churches (10 not found). Monasteries, offices, schools, hospitals, cemeteries and congregations with no recognised denomination left out; no contacts or street addresses; private gatherings never shown; Seventh-day Adventists kept. No wealth measure (no open small-area data for Iraq) and no Church Presence Gap Index. Checked by `tests/baghdad_check.js`. Built by scripts kept outside the repository (project files baghdad-church-map/); the page embeds its data.
- Tehran: `tehran/` in this repository → https://churchmaps.org/tehran/ (English only, with Persian and Armenian church names; a Persian or Armenian page needs a native-speaker review). City of Tehran (Tehran Municipality, OpenStreetMap boundary, about 632 km²): 374 areas, 372 neighbourhoods drawn on OpenStreetMap plus two leftover pieces, in 22 municipal districts; 9,693,823 residents (WorldPop 2025 estimate). 17 church buildings, each checked by hand. SAFETY RULE: only church buildings of Iran's recognised Armenian and Assyrian/Chaldean communities and other historic Catholic and Orthodox churches already documented in Wikidata/Wikipedia, GCatholic or OpenStreetMap; no Protestant churches, no house churches or other gatherings, no Persian-speaking congregations, nothing counted or estimated beyond those buildings; no clergy names, contacts, service times, street addresses or Directions link. Distance map: no Church Presence Gap Index, default colour = distance to the nearest church. Checked by `tests/tehran_check.js` (allowed-denomination list). Built by scripts kept outside the repository (project files tehran-church-map/); the page embeds its data.
- Karachi: `karachi/` in this repository → https://churchmaps.org/karachi/ (English only; an Urdu version needs a native-speaker review). Karachi Division: 178 union councils in the 18 towns of 2001–2011 plus the six cantonments (Alhasan Systems union council boundaries, HDX, CC0), 19,100,098 residents (WorldPop 2025 estimate; census 2023: 20.38 million). 76 public church buildings from OpenStreetMap (HOT export) and Overture Maps, each checked by hand with its denomination (6 not found). Only public church buildings of established denominations: small independent congregations, homes, upper floors, offices, schools and convents left out; no contacts or street addresses; Seventh-day Adventists kept. No Church Presence Gap Index (the list is too incomplete). Checked by `tests/karachi_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Dhaka: `dhaka/` in this repository → https://churchmaps.org/dhaka/ (English only, with Bengali church names; a Bengali page needs a native-speaker review). Dhaka North + Dhaka South City Corporations: 110 areas (2011 census wards, unions, cantonment) in 41 thanas, Census 2022 residents, 33 hand-checked public church buildings. Check: `node tests/dhaka_check.js`. Build scripts and notes outside the repo.
- Athens: `athens/` in this repository → https://churchmaps.org/athens/ (English) and https://churchmaps.org/athens/el/ (Greek). Mainland Attica, 7 regional units and 102 areas (municipalities, municipal units and the city districts of Athens and Piraeus), 3,744,050 residents (ELSTAT census 2021), 1,625 mainstream churches from OpenStreetMap, Overture Maps and Wikidata (cemetery, institutional and small one-source chapels left out); Gap Index with three parts (residents per church, residents 15–64 not in work, growth); checked by `tests/athens_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Almaty: `almaty/` in this repository → https://churchmaps.org/almaty/ (English) and https://churchmaps.org/almaty/ru/ (Russian). City of Almaty, 8 city districts and 143 neighbourhood areas drawn for the map (Voronoi of named places, not official units), 2,348,103 residents (1 Jan 2026 estimate). 92 churches: 91 from the official register of religious sites (religionmap.kz) plus the Armenian Church of St Karapet; registered congregations at flat or office addresses and all unregistered gatherings are never shown. Built by Claude from the cloud; build scripts in the project files (almaty-church-map/). Check: `node tests/almaty_check.js`.
- Jerusalem: `jerusalem/` in this repository → https://churchmaps.org/jerusalem/ (English), https://churchmaps.org/jerusalem/ar/ (Arabic) and https://churchmaps.org/jerusalem/he/ (Hebrew), both right-to-left. Area: the Jerusalem municipal boundary as used by Israel's Central Bureau of Statistics for the 2022 census (includes East Jerusalem, whose status is disputed; stated neutrally on the page), 200 census areas (CBS statistical areas, joined as the census publishes them) in 28 quarters, 1,005,940 residents (Census 2022). 92 churches from OpenStreetMap and Overture Maps, each checked by hand, with family, denomination and type (local congregation, holy site or pilgrimage church, monastery or convent) and curated Arabic and Hebrew names. Only public church buildings: no home gatherings, no contacts; Jehovah's Witnesses and Latter-day Saints left out, Seventh-day Adventists kept. No Church Presence Gap Index on purpose (in Jerusalem it would in effect rank Jewish and Muslim neighbourhoods); default colour = residents without a church within a 15-minute walk. Checked by `tests/jerusalem_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Khartoum: `khartoum/` in this repository → https://churchmaps.org/khartoum/ (English only, Arabic names on church cards where a source gives one; an Arabic page needs a native-speaker review). Khartoum State: 7 localities (OCHA COD-AB) cut into 614 areas (H3 resolution 7 hexagons, because no open neighbourhood boundaries exist), 10,359,461 residents (WorldPop 2025, a pre-war model that does not show wartime displacement). 21 public church buildings of established churches from OpenStreetMap, Overture Maps and GCatholic, each checked by hand. Every card and the top notice say the building's state since the April 2023 war was not checked. No Church Presence Gap Index, no wealth layer (Meta RWI has no Sudan file). No homes, gatherings, compounds, contacts or addresses. Checked by `tests/khartoum_check.js`. Built by scripts kept outside the repository; the page embeds its data.
- Tunis: `tunis/` in this repository → https://churchmaps.org/tunis/ (English) and `tunis/fr/` → https://churchmaps.org/tunis/fr/ (French, made by page_fr_tn.py from the English page; language button keeps the map view). Shows only the 8 church buildings in Grand Tunis that are officially recognised, publicly listed and open (4 Catholic parishes of the Archdiocese of Tunis, St George's Anglican, the Reformed Church, Greek and Russian Orthodox), on 332 areas (OSM imadas in 48 delegations) with WorldPop 2025 residents, Meta RWI and road distance to the nearest church, plus a two-part distance gap. Former churches (Acropolium, Aouina, Mégrine, Radès, ...) and private gatherings are never shown; tests/tunis_check.js holds the allow-list and checks both pages. Build scripts: /mnt/project-files/tunis-church-map/.
- Algiers: `algiers/` in this repository → https://churchmaps.org/algiers/ (English only). Shows only the 4 church buildings in the wilaya of Algiers that are officially recognised, publicly listed and open (Sacred Heart Cathedral, Our Lady of Africa, the diocesan house chapel in El Biar, Holy Trinity Anglican), on the 57 communes with WorldPop 2025 residents, Meta RWI and road distance to the nearest church (two-part distance gap, as Dubai/Doha). It must never show closed churches, old churches now used for other purposes, or private gatherings; `tests/algiers_check.js` fails if a church lacks two sources or if any church point lies outside the central communes checked by hand. Built by scripts kept outside the repository; the page embeds its data.
- Casablanca: `casablanca/` in this repository → https://churchmaps.org/casablanca/ (English) and https://churchmaps.org/casablanca/fr/ (French), with a language button that keeps the map view. Shows only the 10 church buildings in Greater Casablanca that are officially recognised, publicly listed and open (6 Catholic from the Archdiocese of Rabat's parish list, EEAM temple, St John the Evangelist Anglican, Russian and Greek Orthodox), on 33 arrondissements and communes with HCP 2024 census residents, Meta RWI and road distance to the nearest church (two-part distance gap, as Dubai/Doha/Algiers). It must never show, hint at, count or estimate private gatherings, and never shows clergy names, contacts or service times; `tests/casablanca_check.js` holds an allow list of the 10 churches (id + position) and fails on anything else, on both pages. Built by scripts kept outside the repository; the page embeds its data.
- Niamey: `niamey/` in this repository → https://churchmaps.org/niamey/ (English) and https://churchmaps.org/niamey/fr/ (French, with a language button that keeps the map view). Niamey Capital District, 5 arrondissements, 160 areas (35 OpenStreetMap quartier outlines + 125 Voronoi cells around OpenStreetMap place points, approximate), 1,581,430 residents (WorldPop 2025). 23 publicly listed churches, each checked by hand: 9 Catholic parishes named on the Archdiocese of Niamey's website (placed from OpenStreetMap or decoded GCatholic map points; St Michael, St Joseph and St Monica approximate at their quartier) and 14 Protestant/evangelical churches named on OpenStreetMap. Two-part distance gap (residents + road km), as Algiers/Dubai/Doha. Never shows private gatherings, clergy names or contacts. `tests/niamey_check.js` checks the list of churches (a new church needs a source check and an update there). Build scripts: project files niamey-church-map/.
- Riyadh: `riyadh/` in this repository → https://churchmaps.org/riyadh/ (English only). Saudi Arabia has no public church, so the map counts none: it shows the 189 districts of Riyadh city by estimated residents (2022 census total shared out by the Kontur grid), Metro access and road distance to the nearest public church abroad, and lists six public churches in Bahrain, Qatar and Kuwait. It must never show private, home, compound or embassy gatherings; `tests/riyadh_check.js` fails if any church point lies inside Saudi Arabia. Built by scripts kept outside the repository; the page embeds its data.
- Sana'a: `sanaa/` in this repository → https://churchmaps.org/sanaa/ (English only). No church building in Sana'a is open for public worship, so the map counts none: it shows 473 areas (drawn around OpenStreetMap named places) in the 10 districts of Amanat al-Asimah (OCHA COD-AB), residents = Yemen Population Taskforce 2025 district estimates incl. displaced people shared out by WorldPop 2025, and straight-line distance to 11 public churches of recognised churches in Eritrea, Djibouti and Oman. Safety rule (tests/sanaa_check.js): no church point inside Yemen; never show, count or estimate private gatherings, converts or believers; no names of people. Build scripts: /mnt/project-files/sanaa-church-map/.
- Kabul: `kabul/` in this repository → https://churchmaps.org/kabul/ (English only). Afghanistan has no church building open to the public, so the map counts none: it shows Kabul's 22 city districts and 1,278 H3 cells by WorldPop 2025 residents, growth since 2020 and road distance (through Torkham) to the nearest public church abroad, and lists five public churches in Peshawar, Termez and Dushanbe. It must never show, count or hint at private gatherings, converts or estimates of Christians, and names no people; `tests/kabul_check.js` fails if any church point lies inside Afghanistan or the page mentions such things. Built by scripts kept outside the repository; the page embeds its data.
- UK Christian events and the UK & Ireland Chinese church map moved to project500.cc on 26 December 2026 (`project500.cc/ukchristianevents/`, `project500.cc/ukchinesechurches/`); their files, tools and checks now live in the `ginnydebrief` repository and were removed from this one.
- Tokyo is a standalone map under [`tokyo/`](tokyo/) at https://churchmaps.org/tokyo/. Serve the repository over HTTP to test its local JSON files. The [methods](https://churchmaps.org/tokyo/#v=about) explain neighbourhood locations and coverage.

This is the GitHub Pages user site (`freddylaw17.github.io`); its custom domain
`churchmaps.org` (file `CNAME`) also applies to the project sites above.

[Research and citations](research/README.md) covers the dated aggregate tables, how to reproduce them and how to review an archive candidate.

`tests/parity_check.js` checks that the New York, Tokyo and Shenzhen maps keep the legend controls, filter notes, area-card reference line and usage events that the London map introduced (10–18 Dec 2026). The shared usage-event script is `vendor/track.js`.

## Search and AI visibility (rule set 23 Dec 2026)

Every map is written so that search engines and AI assistants (ChatGPT, Claude, Perplexity, Google
AI Overviews) can find it, read it without running JavaScript, and quote it correctly. When a map is
added or rebuilt:

1. **Run `node tools/seo_pages.js <city>`** (no argument = every map on the home page). It opens the map
   in a browser, copies what the map itself shows, and writes, for the English page and each language version:
   - `<city>/facts/`: findings, method and sources, a "how to quote" sentence, how to cite, the data
     downloads, with `FAQPage`, `Dataset` and `BreadcrumbList` markup;
   - `<city>/churches/`: every church in one plain table (as in the map's table view);
   - on the map page itself: a meta description of 160 characters or fewer (the longer text stays in
     `og:description`), the CSV and GeoJSON files as `distribution` in its `Dataset` markup, and links to
     the two pages in `<noscript>`;
   - the generated blocks of `sitemap.xml` (with `lastmod`) and `llms.txt`.
   Nothing is typed by hand, so the pages always agree with the map. Never edit the generated pages;
   rebuild them. Maps with a hand-made facts page (London, Hong Kong, New York, Tokyo, Shenzhen) are left alone.
2. **Map page rules:** `<html lang>`; title 15–100 characters; meta description 50–160 characters;
   canonical = the page's own address; `og:image` (the home-page preview) and `twitter:card`;
   reciprocal `hreflang` between the English page and its language versions, plus `x-default`;
   a `<noscript>` summary of 40 words or more; a schema.org `Dataset` with name, description, licence,
   creator and every downloadable file; listed in `sitemap.xml` with `lastmod` and in `llms.txt`.
3. **Site rules:** `robots.txt` allows every crawler and names the AI crawlers; `/ppt/`
   stays `noindex` and out of `sitemap.xml` and `llms.txt`; the `llms.txt` introduction does not state a
   number of cities; no private mobiles, personal e-mail addresses or claude.ai links in generated pages.

`tests/seo_check.js` (run by `.github/workflows/check-seo.yml` on every pull request) fails when any
of these breaks, including a facts page made from an older version of its map:
`node tests/seo_check.js`. Bing and other IndexNow engines are told about changes by
`.github/workflows/indexnow.yml` after each publish.

**High-gap area pages (23 Dec 2026).** After `seo_pages.js`, run **`node tools/area_pages.js <city>`**, then
`node tools/seo_pages.js <city>` once more if the city has area pages for the first time (it adds the link
to them). For every area the map marks as a stable high-gap area (top fifth of the Church Presence Gap
Index under at least 95% of 1,000 random weightings), it writes `<city>/areas/<area>/` from the map's own
area card, with a small locator drawing, the nearest churches outside the area and the other high-gap
areas nearby, and one `<city>/areas/` index per city; plus the `area_pages` blocks of `sitemap.xml` and
`llms.txt`. Maps graded "public" in `tools/home_cities.json` never get area pages. `tests/area_pages_check.js`
(in the same workflow) fails if a page is missing, left over, thin (under 150 words), stale against its map,
or breaks the title, description, canonical, markup or privacy rules.

## City figures, data catalogue and Insights (rule set 24 Dec 2026)

The home-page cards are the one reference for each city's headline figures. **`python3 tools/data_catalog.py`**
reads them (with `tools/home_cities.json`, each map's `Dataset` markup, and `tools/external_datasets.json`
for London and Hong Kong, whose folders keep their own builders) and writes:

- `data/cities.json` and `data/cities.csv`: one row per city with listings, residents and their source,
  the card rate and its basis, `listings_per_10k` (listings ÷ residents × 10,000, the same sum for every
  city), coverage grade, the walking figure from the key facts page, dataset version, DOI where one
  exists and a ready-made citation;
- `data/catalog.json` and a `DataCatalog` block in the `<head>` of `/research/`;
- `/compare/` (every city side by side, grouped by coverage; public-buildings-only maps are listed and
  never ranked) and `/insights/` with its articles, each with a "how to quote" box, `Article` markup and
  the author's `Person` id (`https://churchmaps.org/about/#freddy-law`);
- the `data_catalog` blocks of `sitemap.xml` and `llms.txt` ("Start here: quoting ChurchMaps figures").

Run it, then `python3 tools/brand_shell.py`, after any change to a home card, a removal or a rebuild.
`.github/workflows/check-data.yml` runs `tools/data_catalog.py --check` and **`tests/consistency_check.py`**
on every pull request: the second fails when a count in `llms.txt`, a key facts page or `/compare/`
differs from the card (21 `llms.txt` entries had drifted after removals before this check existed).
An Insights article may use only figures from `data/cities.json` or a named file in a map's own data;
London's four counts are written in `LONDON` in the script and checked against the London card.

## Rebuilding the figures (rule set 24 Dec 2026)

Every map's own build scripts are kept under `build/<city>/` (copied 24 Dec 2026 from the working folders the maps were built in). They show exactly how each figure was made, but they read raw downloads (street networks, population grids, census tables) that were not kept, so they do not run on their own. `build/README.md` says what each one needs.

`tools/rebuild/` rebuilds the walking-access measure and the Gap Index from open, pinned inputs that anyone can fetch again:

- `python3 tools/rebuild/access.py <city> --ref <git version>`: residents per church within a 15-minute walk (1,200 m, two-step floating catchment, as in the original builds) on the Overture Maps street and path network (release in the script) with WorldPop 2020 residents scaled to each area's population, once with the current church list and once with the list at `--ref`.
- `python3 tools/rebuild/compare.py <city> <access.json>`: rebuild-consistency check against the live figures (rank agreement of residents per church and of the share beyond a walk).
- `python3 tools/rebuild/apply.py <city> <access.json>`: carries the effect of changed listings into the page: residents per church × (rebuilt now ÷ rebuilt before), share beyond a walk + (now − before); areas no changed church can reach keep their figures exactly. Then the Gap Index is recomputed with the same 1,000 seeded weightings (score, rank, rank range, stable top-fifth mark); edits every language page that carries its own data.
- `python3 tools/rebuild/gap.py <city>`: rebuilds the Gap Index from the page's own figures and compares it with the published one.

The **Data page** (`/research/`, linked as "Data" in the home header) ends with an "Every city" table written by `python3 tools/research_cities.py`: every home-page city with its map, key facts, full list and the files in `<city>/data/`. Re-run it after adding a city or a data file; `check-research.yml` runs it with `--check`.

After `apply.py`, run `node tools/seo_pages.js <city>`, `node tools/area_pages.js <city>` and `python3 tools/home_build.py`. The robustness tables in each map's method notes (other walk limits, other need measures) are from the original builds and are not recomputed.

First use (24 Dec 2026), the 14 maps that lost listings in the accuracy check: rank agreement of rebuilt with published residents per church was 0.91 (Lima) to 0.999 (São Paulo), 0.96 median; the Gap Index rebuilt from the page matched the published scores, ranks and stable areas exactly in Manila, Lagos and Toronto. The result in `audits/2026-12-24-rebuild.json`.

## Accessibility (rule set 24 Dec 2026)

`tests/a11y_check.js` (every pull request, `.github/workflows/check-a11y.yml`) opens every map on the home page and each language version at laptop and phone size and fails on any WCAG 2.0/2.1/2.2 A or AA violation found by axe-core. `tools/a11y_fix.py` holds the fixes for what it found on 24 Dec 2026 (church list roles on all template maps, Seoul language link names, Shenzhen tab contrast, legend target size and map label focus). When a map is added or rebuilt, run `python3 tools/a11y_fix.py <city>/index.html <city>/<lang>/index.html`, then `node tests/a11y_check.js <city>`.

## Link check (rule set 24 Dec 2026)

`tools/link_check.py` visits one address per church website on every map and sorts the hosts into ok, error, unreachable and suspect (casino, betting, adult or domain-for-sale pages, or redirects to a parking host). `.github/workflows/link-check.yml` runs it on the 1st of each month and commits the report to `audits/links/YYYY-MM.csv`. Nothing on the maps changes on its own: each suspect host is looked at, real ones go into `tools/bad_websites.tsv` with what the page showed, and `python3 tools/clear_websites.py` takes the links off; aim to clear new lapsed domains within 7 days of the report.

## Accuracy checks (rule set 24 Dec 2026)

Every map lists Christian congregations only, from sources it names. Three tools keep it that way:

- `tests/denylist_check.js` (runs on every PR in check-seo.yml) fails when a listing's name marks another faith, an excluded group or something that is not a congregation (temple, gurdwara, Masonic, Scientology, LDS, Jehovah's Witnesses, kids or youth ministry, restaurant, radio and others), unless the exact name is in its ALLOW list with a reason. It also fails when any page or download links to a domain in `tools/bad_websites.tsv`.
- `python3 tools/remove_churches.py <city> <id or exact name> ...` takes listings off a map: the map data, the area rates, the CSV and GeoJSON downloads and the stated totals. Then run `node tools/seo_pages.js <city>`, `node tools/area_pages.js <city>`, update the home card and the city's line in `llms.txt` and this README by hand, and run `python3 tools/home_build.py`. It does not recompute walking access or the Gap Index; those wait for the next full rebuild.
- `python3 tools/clear_websites.py` blanks every link to a church domain in `tools/bad_websites.tsv` (domains that lapsed and now show a casino, betting or domain-for-sale page). Add a host there with what it showed, then run the tool.

Hand-checked samples go in `tools/accuracy_audits.json` with their verdict file under `audits/`; `tools/seo_pages.js` shows the result on the city's English facts page ("How accurate is this list?") and in its FAQ data. The first sample (24 Dec 2026) covers Toronto, Jakarta, São Paulo, Manila and Lagos, 80 churches each. A recheck of Lagos and Manila the same day (`audits/2026-12-24-lagos-manila-recheck.csv`, seed 20261227; faults were first looked for with a separate sample, seed 20261226, so the published check was not tuned to them) found 18 of 80 Lagos and 21 of 80 Manila listings confirmed, against 4 and 19 before. Optional fields in an audit entry: `before` (a line on the earlier check), `covnote` (replaces the standard coverage caveat) and `errsearch` (where the search for similar errors was made).

All-city screen and sample (24 Dec 2026, rule set): `python3 tools/screen_listings.py [city ...] [--json FILE]` flags, for a person to look at, listings with the same name within 150 m (`dup`), points more than 500 m outside every area (`outside`) and names with a word that usually marks something other than a congregation (`word`). Its first run over 86,249 listings led to 128 duplicates and non-congregations being taken off 18 maps, and a separate pass over the São Paulo census list took off 60 shops, restaurants, clinics, car parks and non-Christian centres; walking access and the Gap Index were then recomputed with `tools/rebuild/` for the 12 maps that lost the most (Nairobi, Accra, Lagos, Toronto, Johannesburg, Buenos Aires, Lima, Kinshasa, Dar es Salaam, Kampala, São Paulo, Sydney); no area entered or left the stable top fifth. A sample of 20 listings per map (`audits/2026-12-24-all-city-sample.csv`, seed `20261226-<city>`, drawn from the lists as they were before that clean-up, 67 maps, 1,249 listings) was checked against independent evidence: an official list or survey as the listing's own source, a Christian place of worship at the same spot or with the same name within 150 m in Overture Maps (release 2026-12-16.0; not counted when the listing itself came from Overture), or the church's own live website (social pages and sites whose domain does not carry the church's name do not count). Every sampled name was read by hand. Result: 875 (70%, 95% range 67–73%) confirmed, 7 errors (0.6%, 0.3–1.2%), and 4 more listings with a wrong church family. Audit entries with `"method": "screen"` say so on the facts page. Matching by name fails across scripts (Greek, Korean, Turkish names against Latin ones), so maps such as Istanbul and Seoul score low for that reason as well.

Evidence level per listing (Lagos and Manila, 24 Dec 2026): each listing carries `ks`, the sources that show it (`dir` diocesan or parish list, `g3` GRID3 field survey, `osm`, `ov` Overture, `web` its own website), and `k` = `a` (on a list or field survey), `b` (two independent sources) or `c` (one source). The map has a "How well checked" filter and the CSV a `how_well_checked` column. A website counts only when it is live and its domain carries the church's own name; denomination-wide sites, social pages and short links do not, and Facebook pages are the same source as Overture. In Lagos, walking access and the Gap Index were recomputed for the new list; in Manila they were not (the walking network is outside this repository), so Manila's 3.5% beyond-walk figure and its Gap Index still rest on the original 3,777 listings.

## Phone layout (rule set 23 Dec 2026)

Every map must work on a phone as well as on a computer. Maps built on the city template (the page has
`.mapbtns`) carry one phone block, written by `tools/phone_fix.py`; on a computer it only adds the
"ChurchMaps" home link at the start of the byline.
When a map is added or rebuilt, **after** the page is written and before `node tools/seo_pages.js <city>`:

1. **Run `python3 tools/phone_fix.py <city>/index.html <city>/<lang>/index.html`** for the page and each
   language version. It is safe to run again; it replaces the old block. When the fix itself is changed,
   run it on every page: `python3 tools/phone_fix.py $(grep -l 'class="mapbtns"' */index.html */*/index.html)`.
2. **Run `node tests/phone_check.js <city>`** (no argument = every map on the home page). It opens each page
   and language version at 360 and 390 px wide as a phone and fails if the page is wider than the phone,
   a header button runs off the screen, a view tab or the "Version" badge breaks, a map button sits outside
   the map, under the +/- zoom control or on another button, the open legend covers the map buttons, the
   "Zoom in" pill is wider than the screen, or a template page lacks the current block from `tools/phone_fix.py`.
   Since 24 Dec 2026 it also fails if there is no "ChurchMaps" home link, if the legend is closed with no
   small legend on the map, if choosing a church in the list opens its card off the screen, or if the page
   loads Google Fonts with a render-blocking stylesheet, or if reading text in the list or card is under 12 px
   (map credits under 11 px).
3. **Run `python3 tools/perf_fix.py <city>/index.html <city>/<lang>/index.html`** (also on its facts,
   churches and area pages). It loads the web fonts without blocking the first paint: on a slow phone this
   took the first paint of Paris and Lagos from about 5.5 s to about 1.2 s (Lighthouse mobile, median of 5).

What the block does on phones: language link and "Copy link" become small icon buttons (one globe button
with a menu when there are two or more language versions), so the view tabs fit one row; map buttons keep
clear of the zoom control; the open legend sits above the map buttons and scrolls; the card sits above the
zoom control; the yellow notice shows three lines with More / Less; the "Zoom in" pill wraps; choosing a
church or area in the list scrolls the map (and its card) back into view; while the full legend is closed a
small legend (measure, colour bar, Lowest / Highest) stays on the map and opens the full one when tapped.
Reading text in the list and card is at least 12 px; map credits 11 px.

**Big maps keep their data in `<city>/d.js`**, not inline in `index.html`. A 3 MB inline `const D=` held
the first paint of Lagos back to 3.8 s on a slow phone; with `lagos/d.js` it is 1.3 s (Lighthouse mobile,
median of 5, 24 Dec 2026). The tools in `tools/` and `tools/rebuild/` read `d.js` when it exists.

`.github/workflows/check-phone.yml` runs `tests/phone_check.js` on every pull request.

## Mission-reader additions (rule set 24 Dec 2026)

From the mission-reader journey review of 24 Dec 2026: a reader who comes to see where the need is should
see how many people are affected, not only rates. City template pages whose `beyond` measure is a 15-minute
walk carry one block written by `tools/mission_fix.py`:

1. a one-line summary above the yellow notice: residents, and how many of them (number and share) have no
   church on this map within a 15-minute walk, with the reminder that unlisted congregations make the true
   number lower (maps with coverage `public` in `tools/home_cities.json` say they show public buildings only);
2. on every area card, about how many residents there are beyond a 15-minute walk and the area's rank by
   that number (1 = most people), beside the Gap Index, which ranks rates;
3. area names in the church search: 3+ letters show up to 5 matching areas; choosing one opens its card.
4. under the summary, a "Use this map" row: a printable prayer sheet made from the page's own data (the
   summary, the 10 areas with most people beyond a walk, the 10 most stable high-gap areas where the map has
   them, one neutral line of prayer and the source), a link to the map's key facts page, and the map's own
   correction form. Maps with coverage `public` get the key facts link only: no prayer sheet, no form.

`tools/area_pages.js` also adds a "By number of people" table (top 20 areas by residents beyond a
15-minute walk) to each `<city>/areas/` index. The home page (`tools/home_build.py`) has one sentence on
what churches per 10,000 does not measure, a "Three kinds of gap" box (data, access, gospel; the gospel gap is
not measured and never estimated on public-buildings maps) and a world-map switch between list coverage
(default) and churches per 10,000; public-buildings cities stay grey in both. Card order is unchanged.

Figures are summed from the page's own area data; nothing about numbers of Christians or private gatherings
is added. When a map is added or rebuilt, after `tools/phone_fix.py` and `tools/perf_fix.py`, **run
`python3 tools/mission_fix.py <city>/index.html <city>/<lang>/index.html`** (safe to re-run; pages without the
template or a 15-minute `beyond` measure are skipped), then **`node tests/mission_check.js <city>`**. The check
compares the summary with an independent sum of the area data and with the page's own access figure, checks
the public-buildings wording, the rank-1 area card, the area search and the prayer sheet, and fails on any JavaScript error.
`.github/workflows/check-mission.yml` runs it on every pull request.

## One definition of a church (rule set 24 Dec 2026)

Freddy chose one rule for every map (24 Dec 2026): a church is a congregation that confesses Christ and the
Trinity as the Nicene Creed states it ("Follow nicea credo and trinity"). Seventh-day Adventist, New Apostolic,
African-instituted (Celestial, Cherubim and Seraphim, Kimbanguist, Zionist) and Universal Church congregations
meet it and are counted like every other church, and so are the Witness Lee local churches (Freddy: "Can
count as normal"). No group is shown separately today; the registry can still list one, and the map then shows
it as its own family with a switch and the rate with and without it. Groups that fail the test are left off
(`tests/denylist_check.js` keeps their names off).

- **`tools/inclusion.json`** is the single list: the rule, each group shown separately with why and with the
  patterns that find it (family name or listing name), and the groups left out. Change a group only there.
- **`tools/inclusion_fix.py`** writes, on every template map page, a line with both rates and a "Show these
  groups on the map" switch (27 languages), and a "What counts as a church" section on each English key
  facts page. Residents come from the home card, so the rate with the groups equals the card.
  `tools/home_build.py` writes the Methods page section `#what-counts` from the same file.
- When a map is added or rebuilt, after `seo_pages.js` and `mission_fix.py`, **run
  `python3 tools/inclusion_fix.py <city>`** (or `--all` after changing the registry), then
  **`python3 tests/inclusion_check.py`**. `.github/workflows/check-inclusion.yml` runs the check on every
  pull request.
- About 25 maps were first built with notes that left New Apostolic or similar groups out. Their key facts
  pages say so; those groups are counted when each map is next rebuilt from its sources.

## Brand (Marine edition 1.2, 24 Dec 2026)

ChurchMaps is Freddy Law's own ministry, so it has its own brand, never London City Mission's. The guide is
`ChurchMaps-Marine-Guide.pdf` with its kit `ChurchMaps-Marine-Kit.zip` (logo SVGs, `church-maps.css`) on Freddy's Drive.

- Colours: Marine `#1D426F` (actions, brand), Ink `#10263F` (text), Paper `#F7F6EF` (page), Mist `#E4EDF7` (selected
  panels), Slate `#455C72` (supporting text). Dark mode: Ink page, panel `#183451`, Paper text, Mist links, Amber
  `#FFBD58` primary buttons and focus with Ink text (never white on Amber).
- Type: Lora 400 for page titles, DM Sans 400/700 for everything else; Noto Sans TC/SC/JP for Chinese and Japanese.
- Controls: 6 px corners, 44 × 44 px targets, 3 px focus ring 2 px away (Ink on light, Amber on dark), underlined inline links.
- Logo: folded map with a cross. Header uses the lockup (inline SVG, `currentColor`); `favicon.svg`, `favicon.ico`
  and `apple-touch-icon.png` use the closed-seam small symbol on Marine; `previews/home-share.png` is the home link preview.
- Words: say "listings", write ChurchMaps as one word, never imply that no church exists, never give a colour to
  spiritual need. Data shading on maps uses the teal scale `#004640 #126960 #409887 #98CBB8 #E2F4EC`
  (darker = fewer churches per resident), kept apart from the Marine controls.
- The home page is built by `tools/home_build.py`; content pages get the shell from `tools/brand_shell.py`; city map
  apps keep their own look until the city-map phase.
- Shared brand shell (`brand/`): `brand.css` (tokens, header, type, links, focus, buttons; scoped to `body.cm` and
  `.cm-*` classes so it can sit beside a page's own CSS), `header.snippet` (skip link, lockup, Cities / Data / Methods /
  About, Menu on phones), `fonts.snippet` (brand fonts + `brand.css`), and the kit's lockup/symbol SVGs. Page generators
  put these into their pages; never paste a copy by hand.
- `tests/brand_check.js` (workflow `check-brand.yml`) counts, over every page, what the guide asks for and rules out:
  missing shell or brand fonts, the old purple `#3B2A8C`, Bricolage/Public Sans, "Church Maps" in two words, titles
  not ending `| ChurchMaps`, yellow-red heat colours, "No church within", "Version" in the h1, no skip link. Each
  count may fall but never rise above `brand/baseline.json`. After a clean-up run `node tests/brand_check.js --update`
  to lock in the lower numbers; `--list <rule>` prints the pages behind a count. Target: 0 for every rule.
- `tools/title_fix.py` gives every city map the title "<City> church map" (or the same in the page's language,
  e.g. "Carte des églises de Paris") and moves the "Version 1.0" badge out of the title to the end of the byline,
  beside the date (Freddy, 24 Dec 2026). Some builders in `build/<city>/` copy another city's page and replace its old
  title by exact text, so the old title is kept in `data-was`: run `python3 tools/title_fix.py --undo` before such a
  builder and `python3 tools/title_fix.py` after it. CI runs `--check`. A new language page needs its title in `LOCAL`.
- `tools/brand_shell.py` puts the shell on every content page (all pages except map apps, the home page): fonts + `brand.css` before `</head>`, `body.cm` (plus `cm-light` when the page CSS has no dark
  theme), the header after `<body>`, `id="main"` for the skip link, and the old purple in the page CSS swapped for
  Marine. It is idempotent. **Run `python3 tools/brand_shell.py` after any generator that writes content pages**
  (`seo_pages.js`, `area_pages.js`, `research_cities.py`, `remove_churches.py`, a city's facts builder); CI runs it with
  `--check`. `home_build.py` applies it to /methods/ and /changelog/ itself. City map apps keep their own look for now
  (Freddy 24 Dec 2026: keep the yellow-red Gap Index colours and legend wording on the maps).
- `tools/map_shell.py` gives the city map pages (the ones with `<header class="topbar">`) the brand look without
  touching their content, data or scripts: Marine masthead with the ChurchMaps mark, Lora and DM Sans, Marine in place
  of the old purple, 6 px corners and a translated "Skip to the map" link. The yellow-red map colours stay. It is
  idempotent and has `--check` (run in CI). **Run `python3 tools/map_shell.py` after any city builder.** Approved by
  Freddy on the Toronto mock-up, 26 Dec 2026.
- Tokyo and Shenzhen have their own templates, so `tools/map_shell.py` does not touch them: the same brand look is written into `tokyo/style.css` and `tokyo/app.js` (the header) and into the `brand:map` block of `shenzhen/index.html`. Shenzhen keeps its own neutral colours and its two themes; district labels on its map stay sans-serif (Freddy, 26 Dec 2026).
- Wording in every language: say "no church **of this map** within a 15-minute walk" (the phrase each language's prayer
  sheet already uses), never a bare "no church within". Disclaimers such as 'not collected, not "no church"' stay.
- Direction A "Atlas" (Freddy chose it on 25 Dec 2026 from two previewed directions; reference study and
  preview tooling in `tools/design_preview/`). Rules it adds to the guide:
  - The header on every page is a Marine masthead with the white lockup; on Marine, focus rings are Amber. On the home
    page the masthead also holds the headline, the place search (first action) and, from 1024 px, the world map.
  - Spacing tokens `--s1`…`--s9` = 4 8 12 16 24 32 48 64 96 px; grid limit 1280 px with 24 px gutters (16 px on
    phones). Reading pages keep their own narrower column (720-880 px).
  - Home cards have no boxes: a 1 px Ink rule, the rate in Lora 36 px (never for public-buildings-only cities, whose
    figures are not comparable), and a three-bar coverage meter in Marine. Coverage never uses red or green; on the
    world map it is drawn by fill and ring (full dot, ring, thin ring; Mist for public buildings only).
  - Home card thumbnails keep each city map's yellow-red preview (Freddy, 25 Dec 2026: no teal plates).
  - `brand_shell.py` also maps the old grey-violet neutrals in page CSS to Ink, Paper, Slate, Mist and the rule
    colour `#D5DCE3` and sets 10-16 px corners to 6 px. A short script in `header.snippet` puts each table that
    has no scroller into `.cm-scroll` and lets overflowing scrollers take keyboard focus, so no content page
    scrolls sideways on a phone (generators keep writing plain tables).

The overview is calculated from city cards at build time. Never hard-code totals. Population is a mixed-year sum, not a unique headcount.

## Home page cards (rule set 22 Dec 2026)

Every city on the home page gets one card in the London / New York style, and the cards are
ordered by **churches per 10,000 residents, highest first**. When a new map is added, its card must have:

1. A thumbnail made specially for the home page, never a screenshot of the map: a 1200 × 630 PNG in
   `previews/<city>.png`, drawn exactly like London's and New York's. Recipe:
   - background `#eef0f5`; on the left at x = 45 px: "ChurchMaps" (30 px bold), the city name
     (92 px bold, `#3b2a8c`, smaller only if it does not fit), the number of areas (37 px, `#4a4e69`),
     a purple dot with "N mapped" (31 px), the legend title (29 px), the eight-step
     `#ffffcc`→`#800026` ramp and "Lower / Higher" (23 px), and a one-line source credit at the bottom (16 px);
   - on the right: the map's default area colours with white borders, grey for areas with few or no
     residents, and the church points as purple dots with a white rim. No tiles, buttons or panels.
   - Then run `python3 tools/home_webp.py <city>`: it writes `<name>.webp` and `<name>-800.webp` beside the PNG
     and wraps the card image in `<picture>` with lazy loading (first card loads first, second at once, the rest lazily).
   - For any map built on the London/NYC page template, add the city to `CITIES` in
     `tools/make_home_previews.js` and run it (instructions at the top of the file): it reads the
     colours and counts from the live page, so nothing is typed by hand. Tokyo has its own
     `tokyo/tools/make_preview.js` in the same style.
   - The same PNG is the map's **link preview** (what WhatsApp, iMessage, Facebook, LinkedIn and X show):
     every page of the city, its sub-pages included, sets `og:image` and `twitter:image` to
     `https://churchmaps.org/previews/<city>.png` (London and HK pages too, from their own repos).
     `tests/share_check.js` fails any page that shares a screenshot, a missing file, or an image that is not
     1200 × 630 under 300 KB. `make_home_previews.js` records what each image says in `previews/previews.json`,
     and `node tools/make_home_previews.js --check` fails when a map's counts have changed since its image was
     drawn: redraw that city, then run `home_webp.py`. Both run in `check-share.yml`. Apps cache previews,
     so a link already sent keeps its old picture; new shares fetch the new one.
2. `<h2>` city name and the listings count; `N residents · source` on the next line.
3. The rate block worded exactly as London's: the figure, "churches per 10,000 residents",
   and a basis line that starts "Based on N …" saying what was counted.
4. One-line description and an "Open <City> map" button linking to the English main address.

The figure is worked out the same way for every city: the count in the basis line ÷ the residents
on the card × 10,000, shown to two decimals (two significant figures below 0.1). Then insert the
card in rank order. The front page is English only, and it never says how many cities or maps there
are (in the intro, the notes or the meta descriptions) or lists the cities in a description, because
new cities keep arriving.

Freddy confirmed on 23 Dec 2026 to keep this order (most churches per 10,000 residents first).

Generated parts (never edit by hand): `python3 tools/home_build.py` puts the cards in rank order and
adds to each card its **coverage grade** and country from `tools/home_cities.json`, draws the world
overview map (dots coloured by grade; land outline Natural Earth via `tools/world_land.json`), writes the
search box and coverage filter, the "Last updated" date (newest `dateModified` among this repository's
card maps), the JSON-LD list of maps, `/methods/` (every city with grade, basis, residents and notes) and
`/changelog/` (from git history). Coverage grades, set from what each map itself reports:
- `broad`: official, charity or denominational registers plus open maps, cross-checked, no large known gap;
- `partial`: mainly open maps and directories; the map names groups often missing;
- `low`: the map says most churches are not yet on any public list;
- `public`: only public, recognised church buildings, because of law or safety (also: no analytics).
To add a city: paste its card (any place) between `<!-- cards:start -->` and `<!-- cards:end -->`, add it
to `tools/home_cities.json`, then run `python3 tools/home_webp.py <city>`, `python3 tools/home_build.py`
and `python3 tools/analytics.py`. `check-home.yml` runs `home_build.py --check`;
`check-home-speed.yml` runs `tests/home_lighthouse.js` (Lighthouse mobile and desktop: performance
at least 0.90, accessibility, best practices and SEO 100, first load under 900 KB; each mode runs 3 times
and the median-performance run is judged, because single runs on shared CI machines vary).
The line under the intro says "Last updated <date>" (update it when a map changes), the ODbL licence and a
link to /privacy/; the head links /favicon.svg.

`tests/home_cards_check.js` (run by `.github/workflows/check-home.yml`) fails if any card breaks
this layout, if a card image lacks its WebP copies or lazy loading, if "Last updated" is older than a map in
this repository, if a figure does not match its count and population, if the order is wrong, or if the page
states a number of cities or maps:
`node tests/home_cards_check.js`.

Phone layout of the home page (UI/UX review 24 Dec 2026; Freddy 24 Dec: no featured-city shortcuts, no count of
cities, world map closed by default on phones). The cards come straight after the search; the world map, the
listing and population totals and the topic links come after the cards. `tests/home_layout_check.js` (run by
`check-home.yml`) fails at 360 and 390 px if the first card starts below 900 px, a compact card is taller than
120 px, the page is wider than the screen, the world map does not start closed, a search result is off screen
or Enter does not focus it, or a tap near a world-map dot does not reach its card (or, in a cluster, offer a list
of cities with buttons at least 44 px tall): `node tests/home_layout_check.js` (needs `npm i --no-save playwright@1`).

## Privacy and analytics (rule set 23 Dec 2026)

Every page carries the same analytics code, written by `python3 tools/analytics.py` (run it after adding
or rebuilding any page; never paste a Google tag by hand):

- The Google tag loads only if the visitor has not switched analytics off on https://churchmaps.org/privacy/
  (stored in this browser as `localStorage["cm-analytics"]="off"`) and the browser does not send Global
  Privacy Control. Google signals and ad personalisation are off, so the data serves statistics only.
  The cookieless Cloudflare beacon on the home page follows the same switch.
- Maps graded `"coverage": "public"` in `tools/home_cities.json` (only public, recognised church buildings,
  because of law or safety) load **no analytics at all**. They keep a local `gtag()` that only fills an
  in-page array, so the maps' own usage-event code still runs and sends nothing.
- Page builders that write their own HTML (`tokyo/tools/build_pages.py`)
  import `TRACK` from `tools/analytics.py` instead of keeping a copy of the tag.
- Every home-page city must be in `tools/home_cities.json` (country, region, lat, lon, coverage), and
  /privacy/ must name exactly the maps that load no analytics.

`tests/privacy_check.py` (run by `.github/workflows/check-privacy.yml` on every PR) fails otherwise.
