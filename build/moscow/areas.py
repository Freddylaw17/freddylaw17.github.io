# 132 Moscow districts (OSM admin_level 8) + 12 administrative okrugs; population from citypopulation.de (Rosstat census 2010/2021, estimate 1 Jan 2025)
import json,re,geopandas as gpd,pandas as pd
from shapely import wkb
W='/tmp/mo/'
A=json.load(open(W+'osm_admin.json'))
rows=json.load(open(W+'raw/cp_rows.json'))
def num(x):
    x=x.replace(',','');return int(x) if x.isdigit() else None
# citypopulation rows: okrug header then its municipal districts
cp=[];ok=None
for c in rows:
    if c[1]=='Administrative District': ok=c[2];continue
    if c[1]!='Municipal District': continue
    cp.append(dict(native=c[2],latin=c[0],okrug=ok,p02=num(c[3]),p10=num(c[4]),p21=num(c[5]),p25=num(c[6])))
def stem(s):
    s=s.lower().replace('ё','е')
    s=re.sub(r'муниципальный округ|поселение|район|городской округ|\(.*?\)','',s).strip()
    s=re.sub(r'[^а-я ]','',s)
    return ' '.join(w[:-2] if len(w)>5 else w for w in s.split())
ok_osm=[(t,wkb.loads(g,hex=True)) for t,g in A if t.get('admin_level')=='5']
d8=[(t,wkb.loads(g,hex=True)) for t,g in A if t.get('admin_level')=='8']
OKN={'Центральный':'Центральный','Северный':'Северный','Северо-Восточный':'Северо-Восточный','Восточный':'Восточный','Юго-Восточный':'Юго-Восточный','Южный':'Южный','Юго-Западный':'Юго-Западный','Западный':'Западный','Северо-Западный':'Северо-Западный','Зеленоградский':'Зеленоградский','Новомосковский':'Новомосковский','Троицкий':'Троицкий'}
recs=[];un=[]
cpi={}
for c in cp: cpi.setdefault(stem(c['native']),[]).append(c)
for t,g in d8:
    o=[ot['name'].split()[0] for ot,og in ok_osm if og.contains(g.representative_point())]
    o=o[0] if o else None
    cands=[]
    for nm in [t.get('name',''),t.get('alt_name',''),t.get('official_name','')]:
        k=stem(nm)
        if k in cpi: cands=cpi[k];break
    if not cands:
        k=stem(t.get('name',''))
        cands=[c for s,cs in cpi.items() for c in cs if s and (s.startswith(k[:5]) or k.startswith(s[:5]))]
    cands=[c for c in cands if c['okrug']==o] or cands
    if len(cands)!=1: un.append((t.get('name'),o,[c['native'] for c in cands]));continue
    c=cands[0]
    recs.append(dict(osm=t.get('name'),en=(t.get('name:en') or '').replace(' District','').replace(' Settlement',''),ok=o,wd=t.get('wikidata',''),**c,geometry=g))
print('matched',len(recs),'unmatched',un)
used=[r['native'] for r in recs];print('cp unused',[c['native'] for c in cp if c['native'] not in used])
import collections;print('dupes',[k for k,v in collections.Counter(used).items() if v>1])
G=gpd.GeoDataFrame(recs,crs=4326);G.to_pickle(W+'units0.pkl')
print(G.p25.sum(),G.p10.sum(),G.p21.sum())
