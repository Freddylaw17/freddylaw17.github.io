# Dar es Salaam wards: 2022 census residents per ward (NBS via citypopulation.de), spread within each ward by WorldPop 2022 100 m grid;
# growth 2012-22 = 2012 census (NBS ward baseline, HDX) of the 2012 ward the 2022 ward lies in; need = Meta Relative Wealth Index
import json,numpy as np,openpyxl,geopandas as gpd,rasterio,collections
from rasterio.windows import from_bounds
from shapely import wkt,contains_xy
from shapely.geometry import Point
from shapely.ops import unary_union
from scipy.spatial import cKDTree
R='/tmp/dar/raw/'
W=json.load(open('/tmp/dar/wards.json'));G=[wkt.loads(w['geom']) for w in W];REG=unary_union(G)
cod=gpd.read_file(R+'cod/tza_admin3.geojson');cod=cod[cod.adm1_name.str.contains('Dar')].reset_index(drop=True)
P12={}
for r in openpyxl.load_workbook(R+'base2012.xlsx',read_only=True).active.iter_rows(values_only=True,min_row=2):
    if r[1] and 'Dar' in r[1]: P12['TZ'+r[7]]=r[8]
cod['p12']=cod.adm3_srcid.map(P12);print('2012 matched',cod.p12.notna().sum(),'of',len(cod),'total',cod.p12.sum())
par={}
for w,g in zip(W,G):
    pt=Point(w['lo'],w['la']);h=cod[cod.contains(pt)];par[w['id']]=int(h.index[0]) if len(h) else int(cod.distance(pt).idxmin())
kids=collections.defaultdict(list)
for w in W: kids[par[w['id']]].append(w)
for w in W:
    i=par[w['id']];p22=sum(x['pop'] for x in kids[i]);p12=cod.p12[i]
    w['chg']=100*(p22/p12-1) if p12 else None;w['p12par']=p12;w['parent12']=cod.adm3_name[i]
r=rasterio.open(R+'wp2022.tif');minx,miny,maxx,maxy=REG.bounds
win=from_bounds(minx-0.01,miny-0.01,maxx+0.01,maxy+0.01,r.transform);a=r.read(1,window=win);a[a<0]=0
T=r.window_transform(win);ys,xs=np.nonzero(a>0);v=a[ys,xs].astype(float)
lon=T.c+(xs+0.5)*T.a;lat=T.f+(ys+0.5)*T.e
rw=np.array([[float(x) for x in l.split(',')[:3]] for l in open(R+'rwi.csv').read().split('\n')[1:] if l]);rw=rw[(rw[:,0]>-7.4)&(rw[:,0]<-6.4)&(rw[:,1]>38.8)&(rw[:,1]<39.8)]
kt=cKDTree(rw[:,:2]);print('rwi pts',len(rw))
pts=[];A=[]
for w,g in zip(W,G):
    m=contains_xy(g,lon,lat);vv=v[m];tot=vv.sum()
    if tot<=0: print('no grid',w['name']);continue
    pp=vv*w['pop']/tot
    _,ri=kt.query(np.c_[lat[m],lon[m]]);rwi=float((pp*rw[ri,2]).sum()/pp.sum())
    for la,lo,p in zip(lat[m],lon[m],pp): pts.append([round(float(la),6),round(float(lo),6),float(p),w['id']])
    A.append(dict(id=w['id'],name=w['name'],b=w['b'],pop=float(w['pop']),grid=float(tot),chg=w['chg'],rwi=rwi,km2=w['km2'],geom=w['geom'],cut=w['cut'],parent12=w['parent12']))
A.sort(key=lambda a:(a['b'],a['name']))
json.dump(A,open('/tmp/dar/areas.json','w'),ensure_ascii=False);json.dump(pts,open('/tmp/dar/respts.json','w'))
print(len(A),sum(a['pop'] for a in A),len(pts),'worldpop sum',round(sum(a['grid'] for a in A)))
from scipy.stats import spearmanr
print('spearman census vs worldpop',spearmanr([a['pop'] for a in A],[a['grid'] for a in A])[0])
for a in sorted(A,key=lambda a:a['chg'] or 0)[:3]+sorted(A,key=lambda a:-(a['chg'] or 0))[:3]: print(a['name'],round(a['chg'],1),a['parent12'])
