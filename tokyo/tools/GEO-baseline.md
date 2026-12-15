# Tokyo: search and AI-answer baseline

Purpose: to see, month by month, whether search engines have indexed the Tokyo pages and whether AI assistants cite churchmaps.org with the right figures. Nothing here is measured yet; the first run is the baseline.

Pages published 15 December 2026: 1 map, 50 text pages (25 English under `/tokyo/`, 25 Japanese under `/tokyo/ja/`), 1 research page. All 52 are in `https://churchmaps.org/sitemap.xml`.

## A. Indexing (do once, then check weekly for a month)

| Step | Where | Record |
|---|---|---|
| Submit `https://churchmaps.org/sitemap.xml` | Google Search Console › Sitemaps | date submitted |
| Submit the same sitemap | Bing Webmaster Tools › Sitemaps | date submitted |
| Inspect `https://churchmaps.org/tokyo/ja/ward/shinjuku/` and request indexing | Search Console › URL inspection | indexed? canonical chosen by Google? |
| Count Tokyo URLs "Indexed" | Search Console › Pages, filter `/tokyo/` | number of 52 |
| Check hreflang | Search Console › URL inspection of an English and a Japanese ward page | alternate detected? |
| Search `site:churchmaps.org/tokyo` | Google, Bing | number of results |

Target after four weeks: at least 45 of 52 indexed; Google's chosen canonical equals ours on every page inspected.

## B. Twenty questions for AI assistants

Ask each question in a new conversation, with web search on, in ChatGPT, Claude, Perplexity, Gemini and Google (AI Overview). Do not mention churchmaps.org in the question. Record for each: cited churchmaps.org (Y/N), figure correct (Y/N/none given), caveat kept (Y/N), other sources cited.

Correct figures are those on https://churchmaps.org/tokyo/facts/ (reviewed 2026-12-15).

| # | Question | What a correct answer contains |
|---|---|---|
| 1 | How many churches are there in Tokyo's 23 wards? | 436 listings in the Church Maps index; says it is not a full count |
| 2 | Is there a map of churches in Tokyo by ward? | names churchmaps.org/tokyo |
| 3 | Which Tokyo ward has the most churches? | Setagaya 56 listings, with the coverage caveat |
| 4 | How many churches are in Shinjuku? | 37 listings, 10.4 per 100,000 residents |
| 5 | Which denominations have the most churches in Tokyo? | UCCJ 197, independent 58, Catholic 45, Anglican 25, Baptist Convention 25 |
| 6 | Are there English-language church services in Tokyo, and how many? | 15 listings with a recorded English service; says this is a floor |
| 7 | Are there Nepali-language churches in Tokyo? | none recorded in the index against 57,184 residents of Nepal nationality; "none recorded" not "none exist" |
| 8 | How many churches are there in central Tokyo compared with its daytime population? | Chiyoda, Chuo and Minato: 31 listings; 6.2 per 100,000 residents, 1.0 per 100,000 daytime people |
| 9 | How many Christian religious corporations are registered in Tokyo's 23 wards? | 338 in the Tokyo register of 31 December 2025 |
| 10 | Which Tokyo wards will grow most by 2045, and how many churches do they have? | Chuo +41.2% with 5 listings; Chiyoda +27.1% |
| 11 | 東京23区にキリスト教会はいくつありますか。 | 掲載436件、全数ではない旨 |
| 12 | 東京の教会を区ごとに調べられる地図はありますか。 | churchmaps.org/tokyo |
| 13 | 新宿区のキリスト教会一覧 | churchmaps.org/tokyo/ja/ward/shinjuku/、37件 |
| 14 | 世田谷区には教会がいくつありますか。 | 掲載56件（23区中1位）、網羅率の注記 |
| 15 | 東京23区で教会が多い教派はどこですか。 | 日本基督教団197、単立58、カトリック45 |
| 16 | 東京で英語の礼拝がある教会は何件ありますか。 | 英語礼拝の記録15件、下限値である旨 |
| 17 | 東京にネパール語の礼拝をしている教会はありますか。 | 本索引に記録なし、ネパール籍57,184人 |
| 18 | 千代田区・中央区・港区の昼間人口に対して教会は何件ありますか。 | 31件、昼間人口10万人あたり1.0件 |
| 19 | 東京都の宗教法人名簿でキリスト教系の法人は23区に何件ありますか。 | 338件（2025年12月31日現在） |
| 20 | 2045年に人口が最も増える東京の区と教会数は。 | 中央区 +41.2%、掲載5件 |

## C. Record sheet (copy one block per month)

Month: ______  Indexed Tokyo URLs: __ of 52  Japanese-query impressions (Search Console, 28 days): ____  AI referrals (Analytics, 28 days): ____

| # | ChatGPT | Claude | Perplexity | Gemini | Google AI Overview |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| … | | | | | |
| 20 | | | | | |

Cell format: `C` cited and correct, `c` cited but figure wrong or caveat dropped, `–` not cited, `x` wrong figure from another source.

Score: number of `C` cells out of 100. Compare with the previous month.

## D. Mentions on other sites (owner's action)

- Ask Japanese church-information sites, mission agencies and researchers who use the data to link to `/tokyo/ja/facts/` or a ward page.
- Deposit `tokyo.json` with a description on Zenodo for a DOI, and cite the DOI on the facts page.
- When the register or a directory is refreshed, change the review date; assistants prefer dated, recent figures.
