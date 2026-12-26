# Changelog

## 24 December 2026 (phone layout and accessibility)

- The brand is now written as one word, "ChurchMaps", in page titles, share tags, the credit line and breadcrumbs (Freddy, 24 Dec 2026).
- On a phone the four view tabs (Map, Compare, Findings, Method) no longer cut off their words: the tab bar had a fifth, empty column. "Show them now 立即顯示" fits on a 360 px phone.
- A "Church Maps" link to the home page now leads the credit line, on phones and laptops.
- Five buttons (Show them now, Legend, Churches, 3D, Copy link) now give screen readers the same name that is shown on the button (WCAG 2.5.3).
- New check `tests/phone_a11y_check.js`, run on every push: page width at 360 and 390 px, cut-off button text, home link, axe-core WCAG 2.2 A and AA on phone and laptop.

## 11 December 2026 ("Export image 匯出圖片": a map you can take into a meeting)

- The dataset is archived on Zenodo with a DOI: [10.5281/zenodo.25258060](https://doi.org/10.5281/zenodo.25258060) (version 1.0.1). The DOI is in `CITATION.cff`, the README, the map's Dataset structured data and the citation line on the facts page.

- Google Analytics tag (G-SY36GE11P8) added to the map and every area page, so visits can be counted in Google Analytics. New `track.js` records four actions without identifying anyone: a search, a church card opened, a map image exported, a link copied.

- A new button beside "Copy link" saves the current map as one 1600 x 900
  picture that can be read on its own. Its title line gives the area, which
  churches are shown and what the colours count, for example "香港 Hong Kong |
  顯示 158 間教會 Showing 158 churches：宣道會 | 底色 Colour：每萬人教會數（計算全部
  1,555 間）".
- The picture also carries the legend with its "darker means" line, the count of
  areas with no recorded church, the data and revision dates, the licence, the
  export date and the link back to the view.
- It is always drawn in the light theme. It does not work in the 3D view; the
  button says so.
- No QR code yet: nothing in the build environment could check that a generated
  code scans correctly, so the full link is printed instead.
- `mapexport.js` draws the picture. `tests/page_check.js` checks its size,
  title, legend line, date, licence and link.

## 11 December 2026 (filters no longer silently recolour the map)

- Before: with "Churches per 10,000 people" on the map, any filter or search
  recounted the colours using only the matching churches, while the legend title
  stayed the same. Choosing one denomination turned the map into that
  denomination's map without saying so. Other measures ignored filters.
- Now the colours always count all 1,555 churches unless the reader asks
  otherwise. With a filter on, the legend says so and offers a switch, "Count
  only the N matching 只計符合篩選的 N 間". When it is on, the legend title becomes
  "Matching churches per 10,000 people 符合篩選的教會（每萬人）".
- Other measures say "Colours are not affected by your filters".
- `tests/page_check.js` checks each of these.

## 10 December 2026 (search results: descriptions)

- Descriptions for search results are shorter. District pages give one Chinese
  sentence and one English sentence, each complete, instead of text cut off in
  the middle of a word. The map page's English sentence is shorter.

## 10 December 2026 (dates that search engines and AI assistants read)

- `data.json` now records when the data was last revised (9 December 2026, the
  Address Lookup Service corrections) beside when it was collected (25 November
  2026). Key facts shows both; the district pages and the map page's structured
  data use the revision date as `dateModified`.

## 10 December 2026 (church card: what a visitor needs comes first)

- A church card now opens with the name, then one block: address, district and
  nearest MTR, worship language, and buttons for the church's own website and
  directions. It says plainly that service times are not in this dataset.
- A church with no address in the directory says so and offers no directions.
- The tradition and denomination tags and the "Suggest a correction" link moved
  down, above "Denomination and history".
- `tests/page_check.js` checks the order and the contents of the first block.

## 10 December 2026 (the legend says what dark means; an area card gives the Hong Kong reference)

- The area legend now opens with a line saying which way the colours run:
  "Darker = fewer churches per 10,000 residents 顏色越深，每萬名居民的教會越少".
  It is worked out from the colours drawn, so other measures say "higher" or
  "lower", and the dark purple scheme in dark mode says "Brighter".
- Under the colour bar, the legend counts the areas with no recorded church
  (81 of 452 constituency areas today). It would also list areas left blank for
  having under 1,000 people or no data; no area is in either group at present.
- An area card now starts with this area's value for the measure on the map, the
  middle area in Hong Kong, and the year the figure refers to.
- `tests/page_check.js` checks all three; the no-church count is compared with
  the data files.


## 10 December 2026 (Copy link copied the old address)

- "Copy link" put a `claude.ai/artifact/…` address on the clipboard, the place
  this map was first published, while the address bar showed `churchmaps.org/hk/`.
  The address had been written into the code and was not changed when the map
  moved. It now copies the address of the page you are on. Reported by a reader.
- `tests/page_check.js` now checks that the copied text is the page's own address.

## 10 December 2026 (dark mode: search suggestions could not be read)

- In dark mode the search suggestions showed pale text on a white box (contrast
  1.16 to 1). The box took its text colour from the theme but not its
  background, and its dark rule looked for a class the page never sets. The box
  and its labels now follow the theme.
- Links in a map popup used Leaflet's default blue, which was dim on the dark
  panel (3.4 to 1). They now use the page's accent colour.
- The dark-mode test now also types in the search box and checks the
  suggestions, which is the case the first version of the test missed.

## 10 December 2026 (dark mode: attendance notes could not be read)

- In dark mode the notes "Year not stated" and "Old figure, over 5 years" on a
  church card showed pale text on a pale box (contrast 1.02 and 1.05 to 1). The
  dark theme's text colour was overriding the note's own. Fixed.
- `tests/page_check.js` now opens the page in dark mode on a phone and a desktop
  screen, goes through church cards, Compare, Findings and Method, and fails if
  any text has contrast under 3 to 1 against its background. It does not check
  text drawn on the map itself or over pictures.

## 10 December 2026 (phone: Compare, Findings and Method did nothing)

- On a phone, tapping Compare, Findings or Method changed the highlighted button
  but the screen stayed the same. The page did open, but below the map and the
  church list (about 13,000 px down), because a phone-only rule that lays out
  the map and list was marked `!important` and beat the rule that hides them.
  The hiding rule now wins on phones too, and the page goes back to the top
  when the view changes.
- The fault was in the page from the first published version; it was not caused
  by the speed work of 9 December.
- `tests/page_check.js` now checks that each of these views is on screen after
  its button is used and that the map and list are not. Before, it only checked
  that the page's state had changed, which is why it missed this.

## 9 December 2026 (page check in a real browser)

- New `tests/page_check.js`, run by GitHub Actions on every push next to the data
  checks. It opens the page in Chromium on a phone and a desktop screen, with the
  processor slowed 4 times and each file delayed by 0.3 s, and fails on:
  a JavaScript error; areas or church points that do not match `dcca.json` and `data.json`;
  a layout shift (CLS) over 0.1; main controls that stop working; or a
  `vendor/leaflet-1.9.4.js` that is not the published file.
- Tested against older versions of the page: it fails on the page as it was before the
  speed and layout work of 9 December (layout shift 0.161 and 0.256 on the phone
  screen) and passes on the page as it is now (0.000 to 0.044).
- No change to the page or the data.

## 9 December 2026 (speed and layout shift)

- PageSpeed (mobile) measured layout shifts from 0.004 to 0.343 on different
  runs, render-blocking requests of about 1.5 s (Google Fonts CSS, 103 KB, and
  Leaflet from cdnjs) and a score of 54 to 77.
- Web fonts no longer hold up the first paint and use `display=optional`: when
  they are not there at once, the visit keeps the fallback font instead of
  swapping it in (the Noto Sans TC subsets arrived in many pieces and moved the
  side panel each time).
- Leaflet 1.9.4 is served from this site (`vendor/leaflet-1.9.4.js`, unchanged,
  SHA-256 matching leafletjs.com, with its BSD-2-Clause licence).
- The page now starts in its final layout: the UI stylesheet is in the page head
  instead of being added by script; the header (short tab names, Compare, the
  ⓘ button, Copy link), the phone search bar and the phone control bar under the
  map are written in the HTML, and the phone map gets its final height before
  the first paint. On phones the side panel below the map stays invisible until
  it has been rebuilt.
- Checked with the real Leaflet against the previous version, phone and desktop,
  home view and a saved-view link: page structure, every map layer (position,
  colour, size), the side tabs, the share link and clicks on tabs, Compare,
  About, search, list and Copy link all match, with no errors. Local layout
  shift, 7 runs: previous version 0 to 0.161, now 0 in every run.

## 9 December 2026 (key facts 數據重點)

- New bilingual page `/hk/facts/`: ten questions and answers computed from
  `data.json` by `scripts/build_area_pages.py`, with FAQPage structured data.
  District pages now carry `dateModified`.
- IndexNow: after each GitHub Pages build, the site's URLs are sent to Bing.
## 9 December 2026 (later)

Data, from the Government's Address Lookup Service (fetched in GitHub Actions,
applied offline; see README "Address Lookup Service check"):
- 40 points moved to an ALS point with the same street and number (or building);
  TPU, DCCA and nearest MTR recomputed. The largest moves: 觀塘駿業街58號 1.8 km,
  北角英皇道52-56號 1.7 km, 北角英皇道275號 1.5 km.
- 20 district labels set to the official district; the directory's label kept
  in the new field `dd` (`district_listed` in the exports). District
  mismatches: 22 → 2.
- `meta.coverage` churches per district recounted (11 districts changed).
- Shared-point groups with different addresses: 18 → 11.

Checks:
- `scripts/apply_als.py --check` runs in CI.
- Review lists: `data/review/hk_point_moves.csv`, `hk_district_relabels.csv`,
  `hk_unverified_points.csv` (128 points no ALS candidate supports).

## 9 December 2026

Data:
- 000449 (中華基督教禮賢會梨木樹堂): flag `district_mismatch` → `fixed_district`.
  Its point, district (荃灣區) and DCCA agree.
- `meta.ird` recounted: 240 churches not found on the s88 list, not 242
  (the figure predated the removal of two churches).

Checks:
- `validate.py`: the geocode flag must agree with the polygon test both ways;
  `meta.ird` and the per-district totals in `meta.coverage` must equal the
  counts.
- New `scripts/review_shared_points.py` and `data/review/hk_shared_points.csv`:
  the 135 groups of churches at one point, classed same_building (116),
  different_address (18, to check) and missing_address (1). Run in CI.

Page:
- On phones, a 20 px strip is left clear below the tab row.
- The "Freddy Law" link now goes to linktr.ee/storiusfreddy.
