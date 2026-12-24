# Geocode register addresses with G-NAF; record the mesh block category (residential or not) of each point.
import json,pickle,re,geopandas as gpd,pandas as pd
W='/tmp/syd/work/'
idx=pickle.load(open(W+'gnaf_idx.pkl','rb'))
AB={'road':'rd','street':'st','avenue':'ave','av':'ave','parade':'pde','close':'cl','place':'pl','highway':'hwy','drive':'dr','crescent':'cres','cr':'cres','boulevard':'bvd','boulevarde':'bvd','blvd':'bvd','circuit':'cct','terrace':'tce','lane':'la','ln':'la','court':'ct','grove':'gr','square':'sq','parkway':'pwy','esplanade':'esp','circle':'cir','walk':'wk','gardens':'gdns','promenade':'prom','approach':'app','chase':'ch','broadway':'bdwy','cres':'cres','rd':'rd','st':'st','ave':'ave','pde':'pde','cl':'cl','pl':'pl','hwy':'hwy','dr':'dr','bvd':'bvd','cct':'cct','tce':'tce','la':'la','ct':'ct','gr':'gr','sq':'sq','way':'way','esp':'esp','mall':'mall','row':'row','rise':'rise','view':'vw','vw':'vw','loop':'loop','mews':'mews','cres.':'cres','pkwy':'pwy','pwy':'pwy','gdns':'gdns','prom':'prom','wy':'way','crs':'cres','cnr':'cnr'}
def parse(a):
    a=a.replace(',',' ')
    a=re.sub(r"^\s*(unit|u|suite|ste|shop|level|lvl|l|factory|building|bldg|office)\s*[\w.]+\s+",'',a,flags=re.I)
    a=re.sub(r"\b\w+\s*/\s*(?=\d)",'',a)
    toks=a.split()
    for i,t in enumerate(toks):
        m=re.match(r'^(\d+)[a-zA-Z]?(?:-\d+[a-zA-Z]?)?$',t)
        if not m: continue
        for j in range(i+2,min(len(toks),i+6)+1):
            ty=toks[j-1].lower().strip('.')
            if ty in AB and j-1>i+1:
                nm=' '.join(x.lower().replace("'","") for x in toks[i+1:j-1])
                nm=re.sub(r'^(saint) ','st ',nm); nm=re.sub(r'^(mount) ','mt ',nm)
                return m.group(1),nm+' '+AB[ty]
    return None
K=json.load(open(W+'acnc_cong.json'))
st={'gnaf':0,'none':0,'office':0}
for k in K:
    k['g']=None
    if k['office'] or not k['a']: st['office']+=1; continue
    p=parse(k['a'])
    r=None
    if p:
        r=idx.get((p[0],p[1],k['town']))
        if not r:
            for alt in (p[1].replace(' st ',' saint '),p[1].replace('mt ','mount ')):
                r=r or idx.get((p[0],alt,k['town']))
    if r: k['g']=dict(la=float(r[0]),lo=float(r[1]),bn=r[2],how='gnaf'); st['gnaf']+=1
    else: st['none']+=1; k['unparsed']=k['a']
mb=gpd.read_file(W+'mb/MB_2021_AUST_GDA2020.shp',columns=['MB_CODE21','MB_CAT21','GCC_CODE21'],where="GCC_CODE21='1GSYD'")
g=[(i,k['g']['lo'],k['g']['la']) for i,k in enumerate(K) if k['g']]
pts=gpd.GeoDataFrame({'i':[x[0] for x in g]},geometry=gpd.points_from_xy([x[1] for x in g],[x[2] for x in g]),crs=4326).to_crs(mb.crs)
j=gpd.sjoin(pts,mb,how='left',predicate='within')
for i,c in zip(j.i,j.MB_CAT21): K[i]['g']['mb']=c if isinstance(c,str) else ''
json.dump(K,open(W+'acnc_geo.json','w'))
print(st)
import collections;print(collections.Counter(k['g']['mb'] for k in K if k['g']))
print([k['unparsed'] for k in K if k.get('unparsed')][:40])
