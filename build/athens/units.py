import json,re,unicodedata,openpyxl,collections
import geopandas as gpd,pandas as pd
from shapely import wkb
from shapely.ops import unary_union
W='/tmp/at/'
A=json.load(open(W+'osm_admin.json'))
def up(s): return ''.join(c for c in unicodedata.normalize('NFD',(s or '').upper()) if unicodedata.category(c)!='Mn').replace('–','-').replace(' - ','-').replace('  ',' ').strip()
RU=[(a['t']['name'],a['t'].get('name:en'),wkb.loads(a['g'],hex=True)) for a in A if a['t'].get('admin_level')=='6' and any(k in a['t']['name'] for k in ['Αθηνών','Πειραιώς','Ανατολικής Αττικής','Δυτικής Αττικής'])]
print([r[0] for r in RU])
ML=unary_union([r[2] for r in RU])
def inside(g,P,th=0.6): return g.intersection(P).area/g.area>th
MUN=[a for a in A if a['t'].get('admin_level')=='7' and inside(wkb.loads(a['g'],hex=True),ML)]
DE=[a for a in A if a['t'].get('admin_level')=='8' and inside(wkb.loads(a['g'],hex=True),ML)]
COM=[a for a in A if a['t'].get('admin_level')=='9']
print('mun',len(MUN),'de',len(DE),'com',len(COM))
# ELSTAT hierarchy
R=list(openpyxl.load_workbook(W+'raw/el/d568502.xlsx',read_only=True).worksheets[0].iter_rows(values_only=True))
E5={};E6=collections.defaultdict(list)
for r in R:
    if r[0]==5 and str(r[1]).startswith('35'): E5[up(r[2]).replace('ΔΗΜΟΣ ','')]=str(r[1])
    if r[0]==6: E6[str(r[1])[:7]].append((up(r[2]).replace('ΔΗΜΟΤΙΚΗ ΕΝΟΤΗΤΑ ',''),str(r[1])))
rec=[]
for m in MUN:
    mn=m['t']['name'];g=wkb.loads(m['g'],hex=True);key=up(mn).replace('ΔΗΜΟΣ ','')
    AL={'ΠΕΤΡΟΥΠΟΛΗΣ':'ΠΕΤΡΟΥΠΟΛΕΩΣ','ΗΛΙΟΥΠΟΛΗΣ':'ΗΛΙΟΥΠΟΛΕΩΣ','ΒΥΡΩΝΑ':'ΒΥΡΩΝΟΣ','ΗΡΑΚΛΕΙΟΥ ΑΤΤΙΚΗΣ':'ΗΡΑΚΛΕΙΟΥ','ΝΕΑΣ ΦΙΛΑΔΕΛΦΕΙΑΣ-ΝΕΑΣ ΧΑΛΚΗΔΟΝΑΣ':'ΝΕΑΣ ΦΙΛΑΔΕΛΦΕΙΑΣ-ΝΕΑΣ ΧΑΛΚΗΔΟΝΟΣ'}
    key=AL.get(key,key);code=E5.get(key) or E5.get(key.replace('-',' - '))
    if not code:
        cand=[k for k in E5 if k.replace('-','').replace(' ','')==key.replace('-','').replace(' ','')]
        code=E5[cand[0]] if cand else None
    if not code: print('NO MUN',mn);continue
    rg=[r for r in RU if g.representative_point().within(r[2])][0]
    des=[d for d in DE if inside(wkb.loads(d['g'],hex=True),g,0.8)]
    el=E6[code]
    if mn in ('Δήμος Αθηναίων','Δήμος Πειραιώς'):
        city='Αθηνών' if 'Αθην' in mn else 'Πειραιά'
        for c in COM:
            if c['t']['name'].endswith('Κοινότητα '+city):
                rec.append(dict(n=c['t']['name'],ne=c['t'].get('name:en',''),mun=mn,mune=m['t'].get('name:en',''),ru=rg[0],rue=rg[1],de=el[0][1],kind='c',geometry=wkb.loads(c['g'],hex=True).intersection(g)))
        continue
    if len(el)==1 or not des or len(des)!=len(el):
        rec.append(dict(n=mn,ne=m['t'].get('name:en',''),mun=mn,mune=m['t'].get('name:en',''),ru=rg[0],rue=rg[1],de=el[0][1] if len(el)==1 else '|'.join(c for _,c in el),kind='m',geometry=g));continue
    for d in des:
        dn=up(d['t']['name']).replace('ΔΗΜΟΤΙΚΗ ΕΝΟΤΗΤΑ ','')
        hit=[c for n,c in el if n==dn or n.replace(' ','')==dn.replace(' ','')]
        if not hit:
            import difflib;hit=[c for n,c in el if difflib.SequenceMatcher(None,n,dn).ratio()>0.8]
        if not hit: print('NO DE',mn,d['t']['name'],[n for n,_ in el])
        rec.append(dict(n=d['t']['name'],ne=d['t'].get('name:en',''),mun=mn,mune=m['t'].get('name:en',''),ru=rg[0],rue=rg[1],de=hit[0] if hit else '',kind='d',geometry=wkb.loads(d['g'],hex=True).intersection(g)))
    if len(des)!=len(el): print('count mismatch',mn,len(des),len(el))
U=gpd.GeoDataFrame(rec,crs=4326)
print(len(U),U.kind.value_counts().to_dict())
U.to_pickle(W+'units0.pkl')
print(U[['n','ne','mun','de']].head(20).to_string())
