# Nairobi wards (85, Red Cross/DHIS2 boundaries with 2009 census counts), residents 2019 = KNBS census sub-county totals
# shared out by the Kontur population grid (H3, 400 m), wealth = Meta Relative Wealth Index (residents-weighted)
import json,re,collections,sqlite3,numpy as np,openpyxl
import geopandas as gpd
from shapely.geometry import shape,Point
from shapely.ops import unary_union
from shapely import wkb
from scipy.spatial import cKDTree
R='/tmp/nb/raw/'
W=gpd.read_file(R+'wa/Kenya_Wards/kenya_wards.shp');W=W[W.county.str.upper().str.contains('NAIROBI')].copy()
cty=[f for f in json.load(open(R+'cod/ken_admin1.geojson'))['features'] if 'Nairobi' in json.dumps(f['properties'])][0]
CTY=shape(cty['geometry']).buffer(0)
print('county area km2',round(CTY.area*111*111,0),'wards area',round(W.geometry.union_all().area*111*111,0))
# census 2019 sub-county totals
wb=openpyxl.load_workbook(R+'census_sc.xlsx');CEN={}
for r in wb.active.iter_rows(values_only=True):
    if r and r[0]=='Nairobi' and r[1]: CEN[r[1].upper().replace("'",'')]=r[2]
print(CEN,sum(CEN.values()))
SC={}
for l in open(R+'adm.geojsonseq'):
    f=json.loads(l.lstrip('\x1e'));p=f['properties']
    if p.get('admin_level')=='6' and f['geometry']['type'] in('Polygon','MultiPolygon'):
        k=(p.get('name') or '').upper().replace(' SUBCOUNTY','').replace("'",'')
        if k in CEN: SC[k]=shape(f['geometry']).buffer(0)
print('osm subcounties',sorted(SC),len(SC))
# WorldPop 2019 constrained 100 m grid, scaled so each census sub-county adds up to its 2019 census total
import rasterio
from rasterio.windows import from_bounds
from shapely import contains_xy
r=rasterio.open(R+'wp2019.tif');minx,miny,maxx,maxy=CTY.bounds
win=from_bounds(minx-0.01,miny-0.01,maxx+0.01,maxy+0.01,r.transform);a=r.read(1,window=win);a[a<0]=0
T=r.window_transform(win);ys,xs=np.nonzero(a>0);vals=a[ys,xs].astype(float)
lon=T.c+(xs+0.5)*T.a;lat=T.f+(ys+0.5)*T.e
m=contains_xy(CTY,lon,lat);lon,lat,vals=lon[m],lat[m],vals[m]
print('pixels',len(vals),'worldpop in county',round(vals.sum()))
sck=np.array(['']*len(vals),dtype=object)
for k,g in SC.items(): sck[contains_xy(g,lon,lat)]=k
for q in np.where(sck=='')[0]: sck[q]=min(SC,key=lambda k:SC[k].distance(Point(lon[q],lat[q])))
fac={k:CEN[k]/vals[sck==k].sum() for k in SC};print({k:round(v,3) for k,v in fac.items()})
pv=vals*np.array([fac[k] for k in sck])
# RWI
rw=[l.split(',') for l in open(R+'rwi.csv').read().split('\n')[1:] if l]
rw=np.array([[float(a),float(b),float(c)] for a,b,c,d in rw if -1.6<float(a)<-1.0 and 36.5<float(b)<37.3]);kt=cKDTree(rw[:,:2])
print('rwi pts',len(rw))
A=[];pts=[]
def nm(s):
    s=re.sub(r'\s+Ward(\s+Ward)?$','',s.strip());s=s.title().replace('Ii','II').replace('Iii','III').replace('Iv','IV').replace("Sarang'Ombe","Sarang'ombe").replace('-Ini','-ini')
    s=s.replace('Iii','III').replace('IIi','III')
    return s.replace('Dandora Area IIi','Dandora Area III')
wid=np.array([None]*len(pv),dtype=object);WG=[(w.uid,w.geometry.buffer(0).intersection(CTY)) for _,w in W.iterrows()]
for u,g in WG: wid[contains_xy(g,lon,lat)]=u
miss=np.where(wid==None)[0];print('pixels outside wards',len(miss),round(pv[miss].sum()))
for q in miss: wid[q]=min(WG,key=lambda t:t[1].distance(Point(lon[q],lat[q])))[0]
d,ri=kt.query(np.c_[lat,lon]);RW=rw[ri,2]
# 2009 census ward counts spread over each ward's grid pattern; 2019 = 2009 x growth of the census sub-county the piece lies in
P09=np.zeros(len(pv));W09={w.uid:float(w.pop2009) for _,w in W.iterrows()}
for u in W09:
    m=wid==u;t=pv[m].sum()
    P09[m]=W09[u]*pv[m]/t if t>0 else 0
G={k:CEN[k]/P09[sck==k].sum() for k in SC};print('growth 2009-19 by sub-county',{k:round(v,3) for k,v in G.items()})
P19=P09*np.array([G[k] for k in sck]);print('2019 total',round(P19.sum()))
for (_,w),(u,g) in zip(W.iterrows(),WG):
    m=wid==u;pop=P19[m].sum()
    sub=re.sub(r'\s+Sub County$','',w.subcounty).strip();sub=re.sub(r'\s+',' ',sub)
    A.append(dict(id=u,name=nm(w.ward),b=sub,pop=float(pop),p09=float(w.pop2009),grid=float(pv[m].sum()),chg=100*(pop/float(w.pop2009)-1),rwi=float((pv[m]*RW[m]).sum()/pv[m].sum()) if pv[m].sum() else None,km2=g.area*111.32*110.57,geom=g.wkt))
for q in range(len(pv)):
    if P19[q]>0: pts.append([round(float(lat[q]),6),round(float(lon[q]),6),float(P19[q]),wid[q]])
A.sort(key=lambda a:(a['b'],a['name']))
for i,a in enumerate(A): a['dcode']=sorted({x['b'] for x in A}).index(a['b'])
json.dump(A,open('/tmp/nb/areas.json','w'),ensure_ascii=False)
json.dump(pts,open('/tmp/nb/respts.json','w'))
print(len(A),round(sum(a['pop'] for a in A)),len(pts))
for a in sorted(A,key=lambda a:a['pop'])[:4]+sorted(A,key=lambda a:-a['pop'])[:4]: print(a['name'],a['b'],round(a['pop']),round(a['p09']),a['rwi'] and round(a['rwi'],2))
from scipy.stats import spearmanr
print('spearman pop19 vs grid',spearmanr([a['pop'] for a in A],[a['grid'] for a in A])[0]);print('spearman pop19 vs pop09',spearmanr([a['pop'] for a in A],[a['p09'] for a in A])[0])
print(sorted({a['name'] for a in A}))
