# UK Christian events (churchmaps.org/ukevents/)

A list of UK Christian events that anyone can read and that churches and Christian organisations can add to.
Additions are moderated: anyone can submit, a person checks each one, and only approved events are published.
The page is **unlisted** for now (`noindex`, not on the home page, not in `sitemap.xml` or `llms.txt`) until it
has been tried by real users; `tests/ukevents_check.js` enforces that.

## How it works

```
Google Form ──► sheet tab "Submissions" (private: names, e-mails) ──► Status = Approved
                                                                           │
sheet tab "Events" (78 researched events) ──────────────────────────► tab "Public" (event facts only)
                                                                           │ published as CSV
GitHub Action ukevents-sync.yml, every morning 05:20 UTC ◄─────────────────┘
   └─ tools/ukevents_build.py: screens every row, writes ukevents/ ─► tests ─► commit ─► GitHub Pages
```

- `tools/ukevents_build.py` builds `index.html`, `about/index.html`, one page per event under `event/<slug>/`,
  and `data/events.json`, `data/events.csv` (downloads), `data/source.csv` (accepted rows, the build input) and
  `data/report.json`. Never edit those by hand. Research notes such as "(CCNI, check)" are stripped before publishing.
- `tools/ukevents_logos.py` saves each organiser's own site icon (from its website, never photos) into `logos/`;
  organisers without one show their initials.
- Location: every card shows the venue, the list has a List / Map switch, and every event page has a map with
  Google Maps, OpenStreetMap and Directions links. Pins come from `data/places.json`, filled by
  `tools/ukevents_geocode.py` (postcodes.io, then OpenStreetMap Nominatim; the nightly sync runs it for new venues).
  Venues that are not one place ("Churches across the UK", "Venue TBC") get no pin and say so. Check every new
  match with `python3 tools/ukevents_geocode.py --list`; fix a wrong one in `places.json` ("how": "checked by hand").
  Map tiles: Esri World Street Map (attribution shown). Leaflet is served from `/vendor/leaflet/`.
- Every row is screened: dates, length limits, a real web link, a UK place, a known date status, and no HTML,
  phone numbers or e-mail addresses in any public field. A failing row is left out and listed in
  `data/report.json`; the rest still publish. If the sheet suddenly has fewer than 70% of the last build's events,
  nothing is written.
- Remarks (optional last column, sheet Events column AC): a short public note shown in a yellow "Note:" box on the
  card and event page, for listings that are unusual (not a church event, only for ministers or staff, not
  mainstream Trinitarian, dates not yet published). Freddy 24 Dec 2026: include such events, but say why.
- schema.org `Event` markup is written only for confirmed, fixed or announced dates, never for estimates.
- `tools/ukevents_form.gs` (Google Apps Script) creates the form, the Submissions tab with
  Status / Reviewer note / Checked on, the Public formula, a new-submission e-mail, and a monthly job that blanks
  submitter names and e-mails 24 months after the event (as the privacy notice says).

## One-time setup (sheet owner)

1. Open the sheet, **Extensions → Apps Script**, paste `tools/ukevents_form.gs`, save, choose
   `setupUkEventsForm` and **Run**; allow access. The log shows the form's public address.
2. In the sheet: **File → Share → Publish to web**, choose the tab **Public** and **Comma-separated values (.csv)**,
   publish, copy the address. Publish only the Public tab, never the whole document.
3. Put the two addresses in `ukevents/config.json` (`form_url`, `csv_url`) and rebuild:
   `python3 tools/ukevents_build.py --fetch`.

## Reviewing submissions

Open the Submissions tab. For each row, open the event's web page and check the date, place and organiser
(and the charity register if a number is given). Set **Status** to Approved or Rejected; "Checked on" fills itself.
Approved events appear the next morning. Events mainly for under-18s are published only if the organiser said it
has a safeguarding policy. Corrections and removals arrive in the same tab: edit the Events tab or reject the row.

## Checks

`node tests/ukevents_check.js` (also run by `.github/workflows/check-ukevents.yml`):
data and pages, no private contact details, unlisted status, Event markup only for non-estimated dates,
screening of `tests/fixtures/ukevents_submissions.csv` (1 good row published, 11 bad rows rejected),
the 70% guard, page width at 360, 390 and 1280 px, filters and shareable filter addresses, and axe-core
(WCAG 2.2 AA + best practice) with no serious or critical problems.

## Before going public

Remove `noindex` (in `head()` of the build script), add the page to the home page, `sitemap.xml` and `llms.txt`,
take `ukevents/` out of `UNLISTED` in `tests/seo_check.js`, and change the unlisted checks in
`tests/ukevents_check.js`. Do this only after five people have tried the page (see the test plan in the project notes).
