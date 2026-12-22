# churchmaps.org

Home page for [churchmaps.org](https://churchmaps.org/). The London and Hong Kong maps are
separate repositories served under this domain; the Shenzhen map is the `shenzhen/` folder here:

- London: [Freddylaw17/london](https://github.com/Freddylaw17/london) → https://churchmaps.org/london/
- Hong Kong: [Freddylaw17/hk](https://github.com/Freddylaw17/hk) → https://churchmaps.org/hk/
- Shenzhen: `shenzhen/` in this repository → https://churchmaps.org/shenzhen/
- New York: `nyc/` in this repository → https://churchmaps.org/nyc/. Versions 1.1 to 1.4 (15–16 Dec 2026) and the 22 Dec legend and usage-count changes were made here, not in [Freddylaw17/nyc](https://github.com/Freddylaw17/nyc), whose `index.html` is still version 1.0. Do not copy that file over `nyc/index.html` until the two are brought back together.
- Tokyo is a standalone map under [`tokyo/`](tokyo/) at https://churchmaps.org/tokyo/. Serve the repository over HTTP to test its local JSON files. The [methods](https://churchmaps.org/tokyo/#v=about) explain neighbourhood locations and coverage.

This is the GitHub Pages user site (`freddylaw17.github.io`); its custom domain
`churchmaps.org` (file `CNAME`) also applies to the project sites above.

[Research and citations](research/README.md) covers the dated aggregate tables, how to reproduce them and how to review an archive candidate.

`tests/parity_check.js` checks that the New York, Tokyo and Shenzhen maps keep the legend controls, filter notes, area-card reference line and usage events that the London map introduced (10–18 Dec 2026). The shared usage-event script is `vendor/track.js`.

## Home page cards (rule set 22 Dec 2026)

Every city on the home page gets one card in the London / New York style, and the cards are
ordered by **churches per 10,000 residents, highest first**. When a new map is added, its card must have:

1. A 1200 × 630 preview image in `previews/<city>.png`, drawn like London's: "ChurchMaps", the city
   name, the number of areas, "N mapped", the legend title with a Lower–Higher ramp, the map's own
   area colours and church points, and a one-line source credit. `tools/make_home_previews.js`
   draws it from the live map page for any map built on the London/NYC template (add the city to its list).
2. `<h2>` city name and the listings count; `N residents · source` on the next line.
3. The rate block worded exactly as London's: the figure, "churches per 10,000 residents",
   and a basis line that starts "Based on N …" saying what was counted.
4. One-line description and an "Open <City> map" button linking to the English main address.

The figure is worked out the same way for every city: the count in the basis line ÷ the residents
on the card × 10,000, shown to two decimals (two significant figures below 0.1). Then insert the
card in rank order and update the "Explore N free maps" count. The front page is English only.

`tests/home_cards_check.js` (run by `.github/workflows/check-home.yml`) fails if any card breaks
this layout, if a figure does not match its count and population, or if the order is wrong:
`node tests/home_cards_check.js`.
