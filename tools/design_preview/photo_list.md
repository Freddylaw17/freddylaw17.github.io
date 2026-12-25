# Photo list for direction A "Atlas" (step 3, 25 Dec 2026; awaiting Freddy's approval)

Finding: the site uses no photographs today. `hk.jpg`, `london.jpg`, `nyc.jpg`, `shenzhen.jpg` and
`previews/*.png` are drawn maps. Direction A works without photographs; every item below is optional and
none goes on the home page (Freddy, 25 Dec 2026: home thumbnails stay the yellow-red map previews).

## Photographs (5)

| No. | Page and position | Subject | Shape, master size | Priority |
|---|---|---|---|---|
| P1 | /about/, above "Why it exists" | A city street with a church building among ordinary buildings, seen from the pavement | 16:9, 1600 x 900 | 1 |
| P2 | /about/, beside "Who" | Portrait of Freddy Law, plain background, taken with his consent | 4:5, 800 x 1000 (shown 240 px wide) | 2 |
| P3 | /use/, above "Before you read any map" | Hands on a printed map or a phone showing a map, no faces | 16:9, 1600 x 900 | 2 |
| P4 | /insights/counting-churches/, under the title | The outside of a public church building with its name board readable | 3:2, 1600 x 1067 | 3 |
| P5 | /insights/walking-distance/, under the title | A residential street on foot level, people small, backs turned or blurred by motion | 3:2, 1600 x 1067 | 3 |

## Graphics to redraw (not photographs)

| No. | File | Problem | Fix |
|---|---|---|---|
| G1 | `previews/home-share.png` (1200 x 630) | Reads "Church Maps" in two words (brand rule: one word) and still has the pre-A Paper look | Redraw: Marine ground, white lockup "ChurchMaps", Lora headline |
| G2 | Share picture of /about/, /use/, /methods/, /compare/, /insights/* | All borrow `previews/london.png`, a map of one city | One shared 1200 x 630 brand card (same drawing as G1, page title as text) |

## Rules every photograph must meet

Source and licence
- Own photograph, or CC0 / CC BY / CC BY-SA from the original uploader's page (not from a re-poster). No
  "editorial use only", no stock with a model-release gap, no AI-generated picture of a real place.
- Recorded for each file in `photos/credits.json`: source page, author, licence and its URL, date fetched,
  changes made. CC BY and BY-SA credits are shown under the picture.

Safety (brand guide: "local street views or public venues with permission; avoid identifiable worshippers and
precise location clues in sensitive areas")
- No identifiable face, no readable vehicle plate, no child as the subject.
- No picture taken in, or captioned as, a public-buildings-only city: Havana, Almaty, Ho Chi Minh City, Cairo,
  Yangon, Istanbul, Baghdad, Doha, Karachi, Dhaka, Shenzhen, Dubai, Tunis, Casablanca, Khartoum, Tehran,
  Algiers, Kabul, Riyadh, Sanaa.
- Only public buildings from outside; never a home, a rented hall in use, or a gathering.
- EXIF and GPS removed. A named building appears only if it is already a public listing on its city map.
- No picture that stands for "need" (poverty, empty pews, darkness): the site never gives spiritual need a look.
- A pictured church is not endorsed: caption says where and what, nothing more.

Files
- Master JPEG as above; served as WebP at 800 and 1600 px wide with `srcset`, `width`/`height` set,
  `loading="lazy"` (none is in the first screen on a phone), at most 150 KB at 1600 px and 60 KB at 800 px.
- Alt text describes what is seen in one sentence; no "image of".
- No text is set over a photograph (so no overlay contrast problem). If that ever changes, run
  `tools/design_preview/photocheck.js`.

Checks before a photograph is accepted (each leaves a record)
1. Licence read on the source page and saved in `credits.json`.
2. `exiftool` shows no GPS or serial fields after export.
3. Face and plate review at 100% zoom by Freddy (a second person, not the one who chose the picture).
4. Byte budget and dimensions checked by script; Lighthouse re-run on the page (performance must not fall
   by more than 2 points; LCP element must not become the photograph on a phone).
5. axe: image has alt text; page still passes.
