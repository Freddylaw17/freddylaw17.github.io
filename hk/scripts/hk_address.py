"""Shared rules for reading Hong Kong addresses and checking an ALS match.

verify(address, candidate) is the acceptance test used by scripts/fetch/als.py
(to decide which addresses to look up again) and scripts/apply_als.py (to
decide which points to change):
  "number"   the candidate is on the same street, and its street number lies
             in the address's number range;
  "building" the address has no street number, and the candidate's building
             or estate name appears in the address;
  None       neither: the match is not verified.
Street names are compared loosely (洲/州 and similar variants, and one name
ending with the other). Standard library only.
"""
import re

FULL = str.maketrans("０１２３４５６７８９ＡＢＣＤ－—", "0123456789ABCD--")
CN = {c: str(i) for i, c in enumerate("〇一二三四五六七八九")}
STREET = r"[一-鿿]{1,6}?(?:道|街|路|里|徑|坊|圍|巷|台|臺|坪)(?:[東南西北中]|西段|東段)?"
VARIANTS = str.maketrans("州埸", "洲場")
REGION = re.compile(r"^(香港|九龍|新界|離島)")


def norm(a):
    a = re.sub(r"\s+", "", a or "").translate(FULL)
    return re.sub(r"([一二三四五六七八九])號", lambda m: CN[m.group(1)] + "號", a)


def numbers(addr):
    """[(street, lo, hi)] for each 'street + number[-number]號' in the address."""
    return [(st, int(lo), int(hi or lo))
            for st, lo, hi in re.findall(r"(%s)(\d+)[A-Za-z]?(?:-(\d+))?號" % STREET, norm(addr))]


def simple_queries(addr):
    """Shorter queries for a second lookup: up to the first street number, and the building name."""
    a = norm(addr)
    out = []
    m = re.search(r"^(.*?%s\d+[A-Za-z]?(?:-\d+)?號)" % STREET, a)
    if m:
        out.append(m.group(1))
    head = REGION.sub("", re.split(r"(地下|\d+字?樓|[一二三四五六七八九十]+字?樓|\d+/F|G/F|室|舖|\(|（)", a)[0])
    b = re.findall(r"[\u4e00-\u9fff]{2,8}?(?:商業大廈|商業中心|工業大廈|大廈|大樓|中心|商場|廣場|花園|閣|苑|邨|村|樓|小學|中學|學校|書院)", head)
    if b:
        name = re.split(r"[號道街路里]", b[-1])[-1]
        area = re.split(r"[號道街路里\d]", head)[0][:2]
        if len(name) >= 3:
            out.append(name if name.startswith(area) else area + name)
    seen, res = set(), []
    for q in out:
        if q and q not in seen and q != a:
            seen.add(q)
            res.append(q)
    return res


def cand_parts(c):
    """(street, lo, hi, building) of an ALS candidate (as stored in als_lookup.json)."""
    try:
        p = c["chi"] if "chi" in c else c["Address"]["PremisesAddress"]["ChiPremisesAddress"]
    except (KeyError, TypeError):
        return None, None, None, ""
    st = p.get("ChiStreet") or {}
    est = p.get("ChiEstate")
    bname = (p.get("BuildingName") or "") + ((est or {}).get("EstateName", "") if isinstance(est, dict) else "")
    f = re.match(r"\d+", (st.get("BuildingNoFrom") or "").translate(FULL))
    t = re.match(r"\d+", (st.get("BuildingNoTo") or "").translate(FULL))
    lo = int(f.group()) if f else None
    hi = int(t.group()) if t else lo
    return st.get("StreetName"), lo, hi, bname


def same_street(a, b):
    a, b = (a or "").translate(VARIANTS), (b or "").translate(VARIANTS)
    # The address's street (the words just before the number) must end with the
    # ALS street name, or the reverse: "汀角路志和里" is 志和里, not 汀角路.
    return bool(a and b) and (a == b or a.endswith(b) or b.endswith(a))


def verify(addr, cand):
    street, lo, hi, bname = cand_parts(cand)
    q = numbers(addr)
    if q:
        if street and lo is not None and any(same_street(s, street) and qlo <= hi and lo <= qhi
                                             for s, qlo, qhi in q):
            return "number"
        return None
    if building_cover(addr, bname) >= 3:
        return "building"
    return None


# Words that name a kind of building, not a building: "社區中心" alone does not
# make 慈雲山(南區)社區中心 the 彩雲社區中心.
GENERIC = {"社區中心", "中心", "大廈", "商業中心", "工業中心", "工業大廈", "商業大廈",
           "花園", "廣場", "大樓", "樓", "閣", "苑", "邨", "村", "地下", "社區會堂",
           "香港", "九龍", "新界"}
ESTATE = str.maketrans("村", "邨")


def building_cover(addr, bname, estates=True):
    """How many characters of the ALS building and estate name the address
    contains, in runs of two or more, not counting runs that are only a
    generic word. 0 when nothing specific matches.

    When the address gives a house number that is not on a street (a village
    house, "田心村251號"), a run naming the village alone does not count: ALS
    then places the village, not the house. With estates=False, a run naming
    only an estate (ending 邨 or 苑) does not count either: it places the
    estate, not the building in it."""
    a = norm(addr).translate(ESTATE)
    house = bool(re.search(r"\d+號", a))
    b = re.sub(r"[\s()（）]|第\d+座", "", (bname or "").translate(ESTATE))
    i = n = 0
    while i < len(b):
        k = 1
        while i + k < len(b) and b[i:i + k + 1] in a:
            k += 1
        run = b[i:i + k]
        if (k >= 2 and run in a and run not in GENERIC and not ((house or not estates) and run.endswith("邨"))
                and not (not estates and run.endswith("苑"))):
            n += k
        i += k
    return n


def district(cand):
    try:
        p = cand["chi"] if "chi" in cand else cand["Address"]["PremisesAddress"]["ChiPremisesAddress"]
        return p["ChiDistrict"]["DcDistrict"]
    except (KeyError, TypeError):
        return None
