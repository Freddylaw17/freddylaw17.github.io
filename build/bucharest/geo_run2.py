# offline placement of listed parishes: cached Nominatim result if any, else the named street (Overture/OSM street
# segments) nearest the sector or commune, else the commune centre
import json,re,sys
sys.path.insert(0,'/tmp/bu/build');import geo
from geo import parse_ro,full_street,street_geocode,fold,NC
import pandas as pd,geopandas as gpd
U=gpd.GeoDataFrame(pd.read_pickle('/tmp/bu/units0.pkl'),crs=4326)
SECPT={};TOWN={}
for d,g in U.groupby('dz'):
    p=g.union_all().representative_point();SECPT[d]=(p.y,p.x)
for _,u in U[U.kind=='i'].iterrows(): p=u.geometry.representative_point();TOWN[fold(u.n)]=(p.y,p.x)
ROM={'I':'1','II':'2','III':'3','IV':'4','V':'5','VI':'6'}
def place(a,sector=None,town=None):
    st,num,sec,loc=parse_ro(a)
    tw=town or loc
    q=f"{full_street(st)} {num}, {tw or 'București'}".replace('  ',' ') if st else None
    if q and NC.get(q):
        r=NC[q][0]
        if r.get('class')!='boundary': return (float(r['lat']),float(r['lon'])),('address' if num and r.get('address',{}).get('house_number') else 'street')
    ref=SECPT.get('Sector '+(sec or sector)) if (sec or sector) else None
    if not ref and tw:
        ref=TOWN.get(fold(tw))
    if st and ref:
        p=street_geocode(full_street(st),ref)
        if p: return p,'street'
    if tw and TOWN.get(fold(tw)): return TOWN[fold(tw)],'locality'
    return None,None
R=json.load(open('/tmp/bu/raw/arb_parishes_raw.json'));out=[]
for p in R:
    if not re.search(r'Sector|Ilfov',p['pr']): continue
    a=re.sub(r'^Adres[ăa]:\s*','',p['contact'])
    sector=ROM.get(re.search(r'Sector (\w+)',p['pr']).group(1)) if 'Sector' in p['pr'] else None
    com=re.search(r'\b(?:com\.|comuna|ora[șs])\s*([^,;]+)',a,re.I)
    ll,prec=place(a,sector,com.group(1).strip() if com else None)
    out.append(dict(p,a=a,ll=ll,prec=prec))
json.dump(out,open('/tmp/bu/raw/arb_geo.json','w'),ensure_ascii=False,indent=0)
import collections;print('arb',len(out),collections.Counter(o['prec'] for o in out))
C=json.load(open('/tmp/bu/raw/cimec_rows.json'));out=[]
for id_,jud,loc,name,rel in C:
    m=re.search(r'\((.*)\)',name);a=m.group(1) if m else ''
    if rel in ('Orthodox','Jehovah Witnesses','Mosaic','Moslem'):
        out.append(dict(id=id_,jud=jud,loc=loc,n=name,rel=rel,a=a,ll=None,prec=None));continue
    mm=re.search(r'\((?:com|ora[sș])\.?\s*([^)]+)\)',loc);town=None if jud=='Bucureşti' else (mm.group(1) if mm else re.sub(r'\s*\(.*','',loc)).title()
    st=re.sub(r'\s*\d+[A-Za-z]?\s*$','',a);num=(re.search(r'(\d+[A-Za-z]?)\s*$',a) or [None,''])[1]
    aa=(st+(' nr. '+num if num else '')) if a else ''
    ll,prec=place(aa,None,town) if aa else ((TOWN.get(fold(town)),'locality') if town and TOWN.get(fold(town)) else (None,None))
    if not ll and aa and jud=='Bucureşti':
        p=street_geocode(full_street(parse_ro(aa)[0] or st),(44.4325,26.1039));ll,prec=(p,'street') if p else (None,None)
    out.append(dict(id=id_,jud=jud,loc=loc,n=name,rel=rel,a=a,ll=ll,prec=prec))
json.dump(out,open('/tmp/bu/raw/cimec_geo.json','w'),ensure_ascii=False,indent=0)
print('cimec',collections.Counter((o['rel'],o['prec']) for o in out if o['rel']!='Orthodox'))
