# churchmaps.org

Home page for [churchmaps.org](https://churchmaps.org/). The London and Hong Kong maps are
separate repositories served under this domain; the Shenzhen map is the `shenzhen/` folder here:

- London: [Freddylaw17/london](https://github.com/Freddylaw17/london) → https://churchmaps.org/london/
- Hong Kong: [Freddylaw17/hk](https://github.com/Freddylaw17/hk) → https://churchmaps.org/hk/
- Shenzhen: `shenzhen/` in this repository → https://churchmaps.org/shenzhen/
- New York: `nyc/` in this repository → https://churchmaps.org/nyc/. Versions 1.1 to 1.4 (15–16 Dec 2026) and the 22 Dec legend and usage-count changes were made here, not in [Freddylaw17/nyc](https://github.com/Freddylaw17/nyc), whose `index.html` is still version 1.0. Do not copy that file over `nyc/index.html` until the two are brought back together.
- Toronto: `toronto/` in this repository → https://churchmaps.org/toronto/ (City of Toronto, 158 neighbourhoods, English only). Built by scripts kept outside the repository; the page embeds its data.
- Tokyo is a standalone map under [`tokyo/`](tokyo/) at https://churchmaps.org/tokyo/. Serve the repository over HTTP to test its local JSON files. The [methods](https://churchmaps.org/tokyo/#v=about) explain neighbourhood locations and coverage.

This is the GitHub Pages user site (`freddylaw17.github.io`); its custom domain
`churchmaps.org` (file `CNAME`) also applies to the project sites above.

[Research and citations](research/README.md) covers the dated aggregate tables, how to reproduce them and how to review an archive candidate.

`tests/parity_check.js` checks that the New York, Tokyo and Shenzhen maps keep the legend controls, filter notes, area-card reference line and usage events that the London map introduced (10–18 Dec 2026). The shared usage-event script is `vendor/track.js`.
