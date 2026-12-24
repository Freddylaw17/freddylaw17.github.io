# Overture-only churches are placed at their listing ('address'); those whose listed address looks like a flat
# (piso, depto, dpto, floor/door such as 2° B, PB, "planta alta") are moved to the middle of their tract ('area').
import json,re,duckdb,collections
C=json.load(open('/tmp/ba/churches0.json'))
ad={i:(a or []) for i,a in duckdb.connect().execute("select id,addresses from '/tmp/ba/raw/ov.parquet'").fetchall()}
FLAT=re.compile(r'\b(piso|depto|dpto|departamento|dto|planta alta|PA|PB|1er piso|of(icina)?\.?\s*\d|torre \w+ (piso|dto))\b|\d\s*[°º]\s*[A-Z0-9]?\b|\b\d{1,2}\s*[°º]?\s*(piso|dto|depto)\b',re.I)
n=collections.Counter()
for c in C:
    if c['p']=='listing':
        f=' '.join((x.get('freeform') or '') for x in ad.get(c.get('ovid'),[]) if x)
        c['p']='area' if FLAT.search(f) else 'address';n[c['p']]+=1
json.dump(C,open('/tmp/ba/churches0.json','w'),ensure_ascii=False);print(n)
