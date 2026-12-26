"""Build the fourteen findings in five themes, preserving existing numeric and borough checks."""
import csv
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EDITION = "December 2026"
DATA_DATE = "10 December 2026"


def _f(x):
    return float(x) if x not in ("", None) else 0.0


def check():
    """Recompute the figures the page states as fact. Returns a list of mismatches (empty = all agree)."""
    W = list(csv.DictReader(open(ROOT / "data/wards.csv", encoding="utf-8")))
    C = list(csv.DictReader(open(ROOT / "data/churches.csv", encoding="utf-8")))
    pop = sum(_f(w["pop"]) for w in W)
    share = lambda k: sum(_f(w[k]) * _f(w["pop"]) for w in W) / pop
    chc = sum(_f(w["chc"]) for w in W)
    den = {}
    for c in C:
        den[c["denom_group"]] = den.get(c["denom_group"], 0) + 1
    top10 = [w["n"] for w in sorted(W, key=lambda w: -_f(w["idx"]))[:10]]
    got = {
        "churches": len(C), "wards": len(W), "residents": round(pop),
        "christian 2021 %": round(share("chr"), 1), "no religion %": round(share("none"), 1),
        "other religion %": round(share("oth"), 1),
        "wards where Christian share rose": sum(1 for w in W if _f(w["dchr"]) > 0),
        "average ward change 2001-21": round(statistics.mean(_f(w["d0121"]) for w in W), 1),
        "average ward change 2011-21": round(statistics.mean(_f(w["dchr"]) for w in W), 1),
        "steepest ward fall": round(min(_f(w["d0121"]) for w in W)),
        "confirmed worship places": round(chc), "residents per confirmed church": round(pop / chc),
        "wards with no confirmed church": sum(1 for w in W if _f(w["chc"]) == 0),
        "robust high-gap wards": sum(1 for w in W if w["rob"] == "true"),
        "Church of England": den.get("Church of England"), "Pentecostal": den.get("Pentecostal"),
        "Catholic": den.get("Catholic"), "Baptist": den.get("Baptist"), "Methodist": den.get("Methodist"),
        "Independent evangelical": den.get("Independent evangelical"),
        "African Initiated (Aladura)": den.get("African Initiated (Aladura)"),
        "no denomination group": den.get(""),
        "founding year known": sum(1 for c in C if c["founded"].strip()),
        "registration date known": sum(1 for c in C if c["reg_date"].strip()),
        "top 10 gap wards": top10,
    }
    want = {
        "churches": 5090, "wards": 684, "residents": 8799689,
        "christian 2021 %": 40.7, "no religion %": 27.1, "other religion %": 25.3,
        "wards where Christian share rose": 27, "average ward change 2001-21": -17.3,
        "average ward change 2011-21": -7.8, "steepest ward fall": -47,
        "confirmed worship places": 3335, "residents per confirmed church": 2639,
        "wards with no confirmed church": 15, "robust high-gap wards": 25,
        "Church of England": 1088, "Pentecostal": 797, "Catholic": 357, "Baptist": 344, "Methodist": 224,
        "Independent evangelical": 387, "African Initiated (Aladura)": 178, "no denomination group": 1182,
        "founding year known": 625, "registration date known": 3586,
        "top 10 gap wards": ["St Dunstan's", "Southall Broadway", "Southall West", "Poplar", "Norwood Green",
                             "Lansbury", "Bromley South", "Hounslow Heath", "Bromley North", "Loxford"],
    }
    return [f"{k}: page says {want[k]}, data gives {got[k]}" for k in want if want[k] != got[k]]


def table(head, rows, note=""):
    h = "".join(f"<th>{c}</th>" for c in head)
    b = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></div>' + \
        (f'<p class="note">{note}</p>' if note else "")


def build(page, e, BASE, upd_iso):
    import json
    bad = check()
    if bad:
        raise SystemExit("findings page disagrees with the data:\n  " + "\n  ".join(bad))
    title = "Understanding London's church landscape | ChurchMaps"
    desc = "Fourteen findings on faith, church locations, language, resources and mission in London, with evidence, methods and limitations."
    body = (ROOT / 'scripts/findings_body.html').read_text(encoding='utf-8').rstrip('\n')
    ld = json.loads("{\"@context\": \"https://schema.org\", \"@graph\": [{\"@type\": \"Report\", \"@id\": \"https://churchmaps.org/london/findings/#report\", \"url\": \"https://churchmaps.org/london/findings/\", \"headline\": \"Understanding London's church landscape\", \"name\": \"Understanding London's church landscape | ChurchMaps\", \"description\": \"Fourteen findings on faith, church locations, language, resources and mission in London, with evidence, methods and limitations.\", \"inLanguage\": \"en-GB\", \"datePublished\": \"2026-12-11\", \"dateModified\": \"2026-12-19\", \"author\": {\"@type\": \"Person\", \"name\": \"Freddy Law\", \"url\": \"https://linktr.ee/freddylaw\"}, \"publisher\": {\"@type\": \"Organization\", \"name\": \"ChurchMaps\", \"url\": \"https://churchmaps.org/\"}, \"license\": \"https://opendatacommons.org/licenses/odbl/1-0/\", \"about\": [{\"@type\": \"Place\", \"name\": \"London\"}, {\"@type\": \"Thing\", \"name\": \"Churches in London\"}, {\"@type\": \"Thing\", \"name\": \"Religion in London\"}], \"isBasedOn\": {\"@id\": \"https://churchmaps.org/london/#dataset\"}, \"isPartOf\": {\"@type\": \"WebSite\", \"name\": \"ChurchMaps\", \"url\": \"https://churchmaps.org/\"}}, {\"@type\": \"Dataset\", \"@id\": \"https://churchmaps.org/london/#dataset\", \"name\": \"The London Church Index: 5,090 churches and 684 wards\", \"description\": \"Directory records and ward-level indicators for Greater London; not a complete census of active congregations.\", \"url\": \"https://churchmaps.org/london/\", \"license\": \"https://opendatacommons.org/licenses/odbl/1-0/\", \"isAccessibleForFree\": true, \"creator\": {\"@type\": \"Person\", \"name\": \"Freddy Law\", \"url\": \"https://linktr.ee/freddylaw\"}, \"dateModified\": \"2026-12-10\", \"temporalCoverage\": \"2001/2026\", \"spatialCoverage\": {\"@type\": \"Place\", \"name\": \"Greater London, United Kingdom\"}, \"keywords\": [\"churches\", \"London\", \"Census 2021\", \"religion\", \"wards\", \"denominations\", \"missiology\"], \"variableMeasured\": [\"denomination\", \"location\", \"languages\", \"annual spending\", \"Christian share of residents\", \"Church Presence Gap Index\", \"churches per 10,000 residents\"], \"distribution\": [{\"@type\": \"DataDownload\", \"encodingFormat\": \"text/csv\", \"contentUrl\": \"https://churchmaps.org/london/data/churches.csv\"}, {\"@type\": \"DataDownload\", \"encodingFormat\": \"text/csv\", \"contentUrl\": \"https://churchmaps.org/london/data/wards.csv\"}, {\"@type\": \"DataDownload\", \"encodingFormat\": \"application/geo+json\", \"contentUrl\": \"https://churchmaps.org/london/data/churches_points.geojson\"}]}, {\"@type\": \"BreadcrumbList\", \"itemListElement\": [{\"@type\": \"ListItem\", \"position\": 1, \"name\": \"ChurchMaps\", \"item\": \"https://churchmaps.org/\"}, {\"@type\": \"ListItem\", \"position\": 2, \"name\": \"London\", \"item\": \"https://churchmaps.org/london/\"}, {\"@type\": \"ListItem\", \"position\": 3, \"name\": \"Findings\", \"item\": \"https://churchmaps.org/london/findings/\"}]}]}")
    return page(title, desc, f'{BASE}findings/', body, ld)


# ---------------------------------------------------------------- borough profiles (briefing appendix)
# The briefing's appendix has one slide per borough. The same figures are computed here from the open data,
# so all 33 boroughs are covered and the numbers move with the data. DECK holds the "short today, needed by
# 2041" pair printed in the briefing for eleven boroughs; profiles() stops the
# build if the computed pair differs, which keeps this code tied to the briefing's method.
DECK = {"Barking and Dagenham": (24, 34), "Barnet": (50, 75), "Brent": (44, 64), "Camden": (16, 18),
        "City of London": (0, 1), "Ealing": (49, 84), "Enfield": (45, 60), "Hillingdon": (52, 73),
        "Hounslow": (50, 61), "Harrow": (48, 58), "Havering": (28, 45)}
LENS = {"A": "one of the five core high-gap wards", "B": "among the wards needing most new churches by 2041",
        "C": "no confirmed church", "D": "among the largest rises in Christian share, 2011–21",
        "E": "among the largest falls in Christian share, 2001–21",
        "F": "deprived, high violence and three churches or fewer", "G": "among the most daytime workers per church"}
WATCH = {"St Dunstan's": "A", "Southall Broadway": "A", "Southall West": "A", "Poplar": "A", "Norwood Green": "A",
         "North Acton": "B", "Blackwall & Cubitt Town": "B", "Hounslow Heath": "B", "Fairlop": "B",
         "Greenwich Peninsula": "B", "Syon & Brentford Lock": "C", "Evelyn": "C", "Barnehurst": "C", "Roxbourne": "C",
         "Heath": "C", "Hounslow West": "D", "Wembley Hill": "D", "Southall Green": "D", "Cranford": "D",
         "Hounslow Central": "D", "Longbridge": "E", "Charville": "E", "Chadwell": "E", "Mayfield": "E",
         "Hillingdon West": "E", "Shepherd's Bush Green": "F", "Hammersmith Broadway": "F", "Finsbury Park": "F",
         "Northbury": "F", "Spitalfields & Banglatown": "F", "Regent's Park": "G", "Brimsdown": "G",
         "Stratford Olympic Park": "G", "Underhill": "G", "Wembley Park": "G"}
WATCH_B = {"Heath": "Barking and Dagenham", "Regent's Park": "Westminster", "Mayfield": "Redbridge",
           "Chadwell": "Redbridge", "Fairlop": "Redbridge", "Evelyn": "Lewisham", "Underhill": "Barnet"}


def _ord(n):
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def profiles(e, BASE):
    """Return {borough: (html, [(question, answer), ...])} for all 33 boroughs."""
    import json
    W = list(csv.DictReader(open(ROOT / "data/wards.csv", encoding="utf-8")))
    C = [c for c in csv.DictReader(open(ROOT / "data/churches.csv", encoding="utf-8")) if c["scope"] != "National body"]
    t = (ROOT / "ur7.js").read_text(encoding="utf-8")
    U = json.JSONDecoder().raw_decode(t[t.index("window.UR7=") + 11:])[0]["w"]
    LR = json.loads((ROOT / "data/ward_languages.json").read_text(encoding="utf-8"))["rows"]

    def stats(ws, cs):
        pop = sum(_f(w["pop"]) for w in ws)
        sh = lambda k: sum(_f(w[k]) * _f(w["pop"]) for w in ws) / pop
        chc = sum(_f(w["chc"]) for w in ws)
        p21 = sum(_f(w["p21"]) for w in ws)
        den = {}
        for c in cs:
            if c["denom_group"]:
                den[c["denom_group"]] = den.get(c["denom_group"], 0) + 1
        return dict(pop=pop, chc=chc, per=pop / chc, none=sh("none"), oth=sh("oth"), abroad=sh("abroad"), imd=sh("imd"),
                    chr=sh("chr"), gr=(100 * (sum(_f(w["p36"]) for w in ws) / p21 - 1)) if p21 else None,
                    spend=sum(_f(c["spend3"]) for c in cs) / pop, n=len(cs),
                    unc=100 * sum(1 for c in cs if c["location_precision"] == "ward_centroid") / len(cs),
                    schools=round(sum(_f(w["cschools"]) for w in ws)),
                    short=sum(U[w["c"]][0] for w in ws), short41=sum(U[w["c"]][1] for w in ws),
                    trad=sorted(den.items(), key=lambda x: -x[1])[:3])

    names = sorted({w["b"] for w in W})
    S = {b: stats([w for w in W if w["b"] == b], [c for c in C if c["borough"] == b]) for b in names}
    L = stats([w for w in W if w["b"] != "City of London"], C)  # growth: the City has one GLA figure only
    Lall = stats(W, C)
    Lall["gr"] = L["gr"]
    bad = [f"{b}: briefing {DECK[b]}, data {(S[b]['short'], S[b]['short41'])}" for b in DECK
           if DECK[b] and DECK[b] != (S[b]["short"], S[b]["short41"])]
    if (Lall["short"], Lall["short41"], round(Lall["per"])) != (978, 1292, 2639):
        bad.append(f"London totals: {(Lall['short'], Lall['short41'], round(Lall['per']))}")
    if bad:
        raise SystemExit("borough profiles disagree with the briefing:\n  " + "\n  ".join(bad))
    by_thin = sorted(names, key=lambda b: -S[b]["per"])
    by_need = sorted(names, key=lambda b: -S[b]["short41"])
    pc = lambda v: f"{v:.1f}%"
    out = {}
    for b in names:
        s = S[b]
        ws = [w for w in W if w["b"] == b]
        thin, need = by_thin.index(b) + 1, by_need.index(b) + 1
        per = f"{round(s['per']):,}"
        nm = 'the City of London' if b == 'City of London' else b
        Nm = nm[0].upper() + nm[1:]
        thin_t = 'the densest of the 33 boroughs' if thin == 33 else 'the thinnest of the 33 boroughs' if thin == 1 else f'{_ord(thin)} thinnest of 33 boroughs'
        need_t = 'the smallest need' if need == 33 else 'the largest need' if need == 1 else f'the {_ord(need)} largest need'
        cmp_ = "thinner than" if s["per"] > Lall["per"] * 1.03 else "denser than" if s["per"] < Lall["per"] * 0.97 else "close to"
        q1 = (f"How many more churches does {nm} need?",
              f"{Nm} has one confirmed church for every {per} residents, {cmp_} the London average of one per 2,639 "
              f"({thin_t}). To match the London average it is {s['short']} "
              f"church{'es' if s['short'] != 1 else ''} short today and would need {s['short41']} more by 2041, "
              f"{need_t} of the 33 boroughs.")
        field = ("mainly people of other religions" if s["oth"] > s["none"] else "mainly people of no religion")
        q2 = (f"What is the religious make-up of {nm}?",
              f"{s['chr']:.1f}% of residents of {nm} said they were Christian in the 2021 Census, {s['none']:.1f}% said they had no "
              f"religion and {s['oth']:.1f}% followed another religion. Residents who are not Christian are {field}. "
              f"{s['abroad']:.1f}% were born outside the UK (London: {Lall['abroad']:.1f}%).")
        langs = sorted([r for r in LR if r[0] == b], key=lambda r: -r[2])[:3]
        lt = "; ".join(f"{r[1]} ({r[2]:,} speakers, {r[4]} church{'es' if r[4] != 1 else ''} tagged with that language)" for r in langs)
        q3 = (f"Which languages other than English are most spoken in {nm}?",
              f"{lt}. Language tags exist for only about one church in nine, so 0 can mean that a church is not "
              f"tagged, not that none exists.")
        tr = ", ".join(f"{k} ({v})" for k, v in s["trad"])
        q4 = (f"Which church traditions are largest in {nm}?",
              f"{tr}, of {s['n']:,} churches indexed. {s['unc']:.0f}% of them have no confirmed meeting place "
              f"(London: {Lall['unc']:.0f}%), and churches with accounts spend £{round(s['spend']):,} per resident a year "
              f"(London: £{round(Lall['spend'])}).")
        qa = [q1, q2, q3, q4]
        watch = [(w["n"], WATCH[w["n"]]) for w in ws if w["n"] in WATCH and WATCH_B.get(w["n"], b) == b]
        wt = ""
        if watch:
            wt = ("<h3>Wards to watch</h3><ul>" + "".join(
                f'<li><a href="{BASE}#w{[w for w in ws if w["n"] == n][0]["c"]}">{e(n)}</a>: {LENS[k]}</li>'
                for n, k in watch) + f'</ul><p class="note">From the 35 wards to watch in the '
                f'<a href="{BASE}findings/#q12">London findings</a>.</p>')
        gr = lambda v: "—" if v is None else f"{v:+.1f}%"
        rows = [["Residents per confirmed church", per, "2,639"], ["Churches short today", s["short"], "978"],
                ["More churches needed by 2041", s["short41"], "1,292"],
                ["Christian, % (2021)", pc(s["chr"]), pc(Lall["chr"])], ["No religion, %", pc(s["none"]), pc(Lall["none"])],
                ["Other religions, %", pc(s["oth"]), pc(Lall["oth"])],
                ["Born outside the UK, %", pc(s["abroad"]), pc(Lall["abroad"])],
                ["Deprivation (IMD 2025 score)", f"{s['imd']:.1f}", f"{Lall['imd']:.1f}"],
                ["Population growth 2021–36 (GLA)", gr(s["gr"]), gr(Lall["gr"])],
                ["Church spend per resident (3-year average)", f"£{round(s['spend']):,}", f"£{round(Lall['spend'])}"],
                ["Churches without a confirmed meeting place", f"{s['unc']:.0f}%", f"{Lall['unc']:.0f}%"],
                ["Schools with a Christian character", s["schools"], Lall["schools"]]]
        html_ = (f"<h2>{e(b)} in the London findings</h2>"
                 + "".join(f"<h3>{e(q)}</h3><p>{e(a)}</p>" for q, a in qa) + wt
                 + table(["Measure", e(b), "London"], rows,
                         f"Computed from the map's open data, by the method of the December 2026 briefing "
                         f"(<a href=\"{BASE}findings/\">all London findings</a>). Parity with the London average is a "
                         f"planning yardstick, not a statement of how many churches are enough."))
        out[b] = (html_, qa)
    assert sum(h.count('<li>') for h, _ in out.values()) == 35, 'the watch list should place 35 wards'
    return out
