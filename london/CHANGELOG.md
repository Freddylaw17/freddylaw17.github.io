# Changelog

## 24 December 2026 (phone layout and accessibility)

- The brand is now written as one word, "ChurchMaps", in page titles, share tags, the credit line and breadcrumbs (Freddy, 24 Dec 2026).
- On a 360 px phone the page was 387 px wide, so it scrolled sideways and cut off the zoom control and the Export button. The control bar under the map now fits.
- The small "rank" and "spend/yr" labels in the church list were too faint (contrast 4.0 to 1); they now pass WCAG AA.
- A "Church Maps" link to the home page now leads the credit line, on phones and laptops.
- The Copy link button gives screen readers the same name that is shown on it (WCAG 2.5.3).
- New check `tests/phone_a11y_check.js`, run on every push: page width at 360 and 390 px, cut-off button text, home link, axe-core WCAG 2.2 A and AA on phone and laptop.

## 11 December 2026 ("Export image": a map you can take into a meeting)

- The dataset is archived on Zenodo with a DOI: [10.5281/zenodo.25258058](https://doi.org/10.5281/zenodo.25258058) (version 1.0.1). The DOI is in `CITATION.cff`, the README, the map's Dataset structured data and the citation line on the facts page.

- Each of the 33 borough pages gains a section "in the London findings": how many churches the borough is short today and by 2041, its religious make-up, its three main languages after English with the number of churches tagged, its largest traditions, any wards on the 35-ward watch list, and a table against London. All figures are computed from the open data by the briefing's method; the build stops if they stop matching the briefing's printed figures for eleven boroughs or the London totals (978, 1,292, 1 per 2,639). Each page also carries these four questions as FAQ structured data.

- New page `/london/findings/`: the December 2026 missiological briefing (89 slides) written out as fourteen questions, each with a one-sentence answer, tables, sources and limits, so that search engines and AI assistants can read and quote it. It carries Report, Dataset and FAQ structured data. `scripts/findings_page.py` recomputes 25 of its figures from the data on every build and stops the build if any has drifted. Linked from the Facts page, the map's no-script text, `llms.txt` and the sitemap.

- Google Analytics tag (G-SY36GE11P8) added to the map and every area page, so visits can be counted in Google Analytics. New `track.js` records four actions without identifying anyone: a search, a church card opened, a map image exported, a link copied.

- A new button beside "Hide churches" saves the current map as one 1600 x 900
  picture that can be read on its own. Its title line gives the area, which
  churches are shown and what the colours count, for example "Old Kent Road,
  Southwark | Showing 28 churches: Worship language: Cantonese | Colour: Church
  Presence Gap Index (0-100) (all 5,090 churches)".
- The picture also carries the legend with its "darker means" line, the data
  date and source, the licence, the export date and the link back to the view.
- It is always drawn in the light theme. The satellite layer comes from another
  server and cannot be exported; the button says so if it is on.
- No QR code yet: nothing in the build environment could check that a generated
  code scans correctly, so the full link is printed instead.
- `mapexport.js` draws the picture from the map layers; `exp12.js` supplies the
  wording. `tests/page_check.js` checks the picture's size, title, legend line,
  date, licence and link.

## 11 December 2026 (with a filter on, the legend says what the colours count)

- Choosing, say, Language: Cantonese cuts the list to 28 churches, but the ward
  colours still describe all 5,090. Nothing on screen said so, and a reader
  could take the dark red for a map of Cantonese churches.
- While any filter or search is on, the legend now says "Area colours still use
  all 5,090 churches, not only the 28 in your list. Filters change the list and
  the dots only." For census measures it says colours are not affected.
- `tests/page_check.js` checks the wording and that the colours do not change.

## 10 December 2026 (search results: title and descriptions)

- The map page's browser title is now "Map of 5,000 London churches, by borough
  and ward | Church Maps", so that it carries the words people search for. The
  name shown on the page is unchanged.
- Descriptions for search results are shorter. The map page's is 149 characters;
  borough pages now end at a full sentence (141 to 158 characters) instead of
  being cut at 300.

## 10 December 2026 (dates that search engines and AI assistants read)

- The data date is now 10 December 2026: the attendance estimates were removed
  and the note on unconfirmed churches was added today. Key facts, the 33
  borough pages and the map's own About text all take the date from one place.
- The map page's structured data now carries `dateModified`, written by
  `scripts/build_area_pages.py`, which also checks it.

## 10 December 2026 ("Show them" seemed to do nothing)

- On a church card, "5 other churches within 500 m · Show them" kept any filter
  already on (for example "Rank: Top 100"), so most of the nearby churches
  stayed hidden and nothing appeared to change. Reported by a reader on a phone.
- "Show them" now clears the other filters so that every nearby church shows,
  and a short message says how many are shown and that filters were cleared.
- `tests/page_check.js` checks this with a filter switched on first.

## 10 December 2026 (church card: what a visitor needs comes first)

- A church card now opens with one block: where the church meets, its Sunday
  times, its languages, and buttons for the church's own website and directions.
- Where the meeting place is not confirmed, the block says so, gives only the
  borough and postcode district, and offers no directions.
- "Sunday attendance: not published" is now one short line instead of a large box.
- The three money figures moved down, to sit just above "Money and accounts".
- `tests/page_check.js` checks the order, the contents of the first block, and
  the unconfirmed case. The dark-mode check caught the new button's text colour
  before release; it is fixed.

## 10 December 2026 (the legend says what dark means; a ward card gives the London reference)

- The area legend now opens with a line saying which way the colours run, for
  example "Darker areas have a higher Church Presence Gap Index." It is worked
  out from the colours drawn, so a measure drawn the other way says "lower".
- A ward card now has a line, just under the three headline figures, with this
  ward's value for the measure on the map, the middle ward in London, and the
  source.
- The "Not all counted" note about unconfirmed churches was being squeezed into a
  small chip after the card opened. It now stays as a full note.
- `tests/page_check.js` checks all three, and reads the ward card after the page
  has settled, as a reader sees it.

## 10 December 2026 (list rows: what the number and the £ figure mean)

- A reader saw "118" and "£727k" on a church's row with no label, next to an
  Income filter, and could not tell that £727k was average yearly spend
  (2023 to 2025), not income (£621k) or the latest year's spend (£682k).
- Each row now says "rank" above the number and "avg spend/yr" under the £
  figure. A line above the list says what both mean and that they are not income
  or attendance.
- `tests/page_check.js` checks that the labels are there.

## 10 December 2026 (Copy link copied the old address)

- "Copy link" put a `claude.ai/artifact/…` address on the clipboard, the place
  this map was first published, while the address bar showed `churchmaps.org/london/`.
  The address had been written into the code and was not changed when the map
  moved. It now copies the address of the page you are on. Reported by a reader.
- `tests/page_check.js` now checks that the copied text is the page's own address.

## 10 December 2026 (dark mode: search suggestions could not be read)

- In dark mode the search suggestions showed pale text on a white box (contrast
  1.16 to 1). The box took its text colour from the theme but not its
  background, and its dark rule looked for a class the page never sets. The box
  and its labels now follow the theme.
- The dark-mode test now also types in the search box and checks the
  suggestions, which is the case the first version of the test missed.

## 10 December 2026 (dark-mode check)

- `tests/page_check.js` now opens the page in dark mode on a phone and a desktop
  screen, goes through church cards, a ward card, Findings, Compare and Method,
  and fails if any text has contrast under 3 to 1 against its background. No
  fault was found on this map. Borough names on the map and text over pictures
  are not checked.

## 10 December 2026 (churches the ward counts leave out)

- The ward figures and the index count confirmed worship places only. The 1,689
  churches without a confirmed place are not spread evenly: 70% of African
  Initiated and 50% of Pentecostal churches, against 2% of Church of England and
  Catholic parishes. A ward can therefore look emptier than it is.
- Each ward card now says how many more churches are registered in the ward at a
  place we could not confirm, and says so plainly where they outnumber the
  confirmed ones (106 of 684 wards).
- Key facts: "wards with no confirmed church building" (15) is now split into 8
  wards with no church on record and 7 with only unconfirmed churches.
- Method: new table by denomination group, and a test of how far the index could
  move. Counting every unconfirmed church at its ward centre keeps the ward
  order almost the same (rank correlation 0.97) and 41 of the top 50; 24 of the
  25 "robust top 50" wards stay. The test is approximate (ward centres, not
  small-area populations).
- The index itself is unchanged.

## 10 December 2026 (attendance estimates removed)

- The map no longer estimates Sunday attendance for any church. A church card
  shows a figure only where the church has published one (224 churches); all
  others show "not published" with a "Send us your figure" link.
- Why: an estimate is our guess about a named church, shown beside published
  facts; about one church in five had a real figure outside the range shown; and
  in the Pentecostal churches we could check the estimate was about a quarter
  too low. A wrong figure can be unfair and offensive to a church and its leaders.
- Data: `data/attendance_estimates.json` is replaced by
  `data/attendance_reported.json`, which holds the 224 published figures only.
  The 1,960 estimates are no longer in the data files.
- Filters: the main filter row shows Annual income (from Charity Commission
  accounts) in place of Sunday attendance. The attendance filters remain under
  "All filters" and now group published figures only.
- Method, Key facts, README and the Zenodo description say the same. The "London
  total" of estimated attendance and the "Rough estimate" label are removed.
- `tests/page_check.js` fails if an attendance estimate appears in the data or
  on a church card.

## 9 December 2026 (page check in a real browser)

- New `tests/page_check.js`, run by GitHub Actions on every push next to the data
  checks. It opens the page in Chromium on a phone and a desktop screen, with the
  processor slowed 4 times and each file delayed by 0.3 s, and fails on:
  a JavaScript error; map markers or ward areas that do not match the data; markers drawn more than
  once at start-up;
  a layout shift (CLS) over 0.1; main controls that stop working; or a
  `vendor/leaflet-1.9.4.js` that is not the published file.
- Tested against older versions of the page: it fails when the start-up change of
  9 December is taken out ("drawn 4 times") and when the last start-up script is
  removed. A shift of 0.031 (one moved style block) stays under the 0.1 limit and
  passes, by design.
- No change to the page or the data.

## 9 December 2026 (layout shift, round 2)

- PageSpeed measured a layout shift of 0.161 once Leaflet came from this site.
  Three causes removed:
  - the "Main filters and shortcuts" box is now in the HTML with its space kept
    (236/223/170 px by screen width) until it is filled, so the list below no
    longer jumps down by about 230 px;
  - web fonts use `display=optional`: when they are not there at once, the visit
    keeps the fallback font instead of swapping it in and moving the text;
  - a `#w…` ward link opens the ward card after start-up, drawn once in the same
    form as when the ward is clicked, instead of being drawn and then rebuilt.
- Measured locally with the real Leaflet: phone 0.025 → 0.003; desktop 0.026 →
  0.015; desktop ward link 0.114 → 0.053. Markers, ward colours, list, legend
  and church cards match the previous version.

## 9 December 2026 (Leaflet served from this site)

- Leaflet 1.9.4 is now served from this site (`vendor/leaflet-1.9.4.js`, with its
  BSD-2-Clause licence) instead of cdnjs. PageSpeed listed the cdnjs copy as
  render-blocking (about 0.9 s): the page waited for a connection to a second
  server. The file is byte-for-byte the published release (SHA-256 matches the
  hash on leafletjs.com). With the real Leaflet, the old and new pages were
  compared on a phone and a desktop, for the home view and the #c… and #w… links:
  all 5,090 markers (position, style, tooltip), all 684 ward colours, the list
  and the legend match, with no errors.

## 9 December 2026 (fonts)

- The Google Fonts stylesheet no longer holds up the first paint (PageSpeed
  listed it as render-blocking, about 0.7 s): it is preloaded and applied when it
  arrives, with a preconnect to fonts.gstatic.com and a <noscript> fallback. Text
  shows in the fallback font until the fonts arrive, as `display=swap` already
  did. Simulated locally with the real Bricolage Grotesque and IBM Plex Mono
  files and a 0.7 s delay: first paint 0.94 s → 0.25 s on a phone; layout
  shift 0.026 (phone) and 0.027 (desktop).

## 9 December 2026 (start-up speed)

- The 5,090 church markers were drawn four times while the page started (each
  start-up step asked for a redraw). They are now drawn once, after the last
  script has run. Money figures use one shared number formatter instead of
  making a new one for every church, and the nearest station for each church is
  worked out in slices so the page stays responsive. Results are unchanged:
  the final markers, tooltips, page content, station distances and deep links
  (#c…, #w…) were compared with the previous version and match exactly.
- The page's full update (list, filter counts, ward colours, markers) also ran
  four times at start-up; it now runs once, after the last script. The finished
  page matches the previous version after its first update. One visible change:
  the list now shows the "attendance figure from …" tags from the start, where
  before they appeared only after the first click or search. Local
  mobile-throttled Total Blocking Time, median of 7 runs, against the version
  before this speed work: 3,921 ms → 1,550 ms.

## 9 December 2026 (layout shift)

- The page no longer jumps while the data loads (PageSpeed reported Cumulative
  Layout Shift 1.25 on mobile). All style blocks now sit in `<head>`; the header
  row with "Copy link", the Churches / Wards / Layers tabs and the phone control
  bar are written in the HTML; the saved panel and the folded phone legend are set
  before first paint. Measured locally: phone 0.55 → 0.03, desktop 0.51 → 0.04.
  The finished layout is unchanged (same positions, pixel-identical screenshots).

## 9 December 2026 (key facts)

- New page `/london/facts/`: eleven questions and answers (counts, the boroughs
  with the fewest and most churches per person, Christian share 2001 and 2021,
  the biggest gaps), each computed from the data by `scripts/build_area_pages.py`,
  with FAQPage structured data. Borough pages now carry `dateModified`.
- IndexNow: after each GitHub Pages build, the site's URLs are sent to Bing.

## 9 December 2026 (borough pages)

- New static pages for each of the 33 boroughs and a ranking page at
  `/london/borough/`: churches, churches per 10,000 residents, confirmed church
  buildings, Christian share 2021 and 2001, the Gap Index with its rank, the five
  wards with the biggest gaps and the full church list, each linking into the map.
  Figures match the map's borough card; `scripts/build_area_pages.py --check` runs in CI.

## 9 December 2026 (label)

- Church card: attendance estimates outside the Church of England now show
  "roughly 50–149" with one "Rough estimate" tag, replacing the two tags
  "Estimated" and "Low confidence". The note under it says in plain words why
  the figure is rough, instead of a credibility score.

## 9 December 2026 (later)

- New monthly GitHub Actions job looks up every postcode in the ONS Postcode
  Directory (postcodes.io) and commits the result to `data/sources/`.
- 205 map points moved to their postcode's centre (`scripts/apply_postcodes.py`,
  log in `data/review/london_point_moves.csv`); `location_precision` gains
  `postcode`. Points flagged outside their borough: 104 → 11.
- Distance from point to its own postcode (records not on a church building):
  90th percentile 1,117 m → 65 m; more than 1 km away 175 → 3.

## 9 December 2026

Data:
- 1,758 `uncertain` notes wrongly said the map point was the charity's
  register contact address. They are reworded for ward-centre points and
  removed where the point is a church building or worship address.
- New `location_precision` on every record; 1,689 ward-centre points are now
  hollow dots and have their own "Map point" filter option.
- 104 points that lie more than 100 m inside another borough are flagged
  (`point_check`, `point_borough`), not moved: the listed borough usually
  matches the postcode, so the point is what needs fixing.
- New `uncertain_tags` (automatic; 6–8% error in hand checks).

Checks: `validate.py` measures each mismatch's distance from the boundary,
fails any unflagged one over 100 m, and checks `location_precision` and the
point flags.

Page:
- On phones, a 20 px strip is left clear below the tab row, away from the
  browser toolbar.
- The "Freddy Law" link now goes to linktr.ee/storiusfreddy.
