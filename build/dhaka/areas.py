# Dhaka study area = Dhaka North (DNCC) + Dhaka South (DSCC) City Corporations (OCHA COD-AB admin3, 2023 boundaries).
# Units = BBS 2011 census wards of the old Dhaka City Corporation (1-92, unified numbering) and the unions added to the city in 2016
# (geoBoundaries BGD ADM4, BBS/OCHA 2015, CC BY 3.0 IGO); pieces of one ward split by a thana line are joined; grouped by thana (geoBoundaries ADM3).
import json,re,collections,numpy as np,rasterio,rasterio.features,csv
from shapely.geometry import shape,mapping,Point
from shapely.ops import unary_union
from scipy.spatial import cKDTree
R='/tmp/dha/raw/';W='/tmp/dha/work/'
cc=json.load(open(W+'cc.json'))['features']
CC={('North' if 'North' in f['properties']['adm3_name'] else 'South'):shape(f['geometry']).buffer(0) for f in cc}
U=unary_union(list(CC.values()))
TH=[(f['properties']['shapeName'],shape(f['geometry']).buffer(0)) for f in json.load(open(R+'gb3.geojson'))['features']]
TH=[(n,g) for n,g in TH if g.intersects(U) and g.intersection(U).area/g.area>0.3]
P=collections.defaultdict(list)
for f in json.load(open(R+'gb4.geojson'))['features']:
    g=shape(f['geometry']).buffer(0)
    if not g.intersects(U): continue
    gi=g.intersection(U)
    if gi.area/g.area<0.5: continue
    nm=re.sub(r'\s*\((part|Part|rest\. Area|Rest\. Area)\)','',f['properties']['shapeName']).strip()
    # which city corporation
    c=max(CC,key=lambda k:CC[k].intersection(gi).area)
    P[(nm,c)].append(gi)
print('units',len(P))
# OSM place names for a locality hint
PL=[]
for e in json.load(open(R+'place.json'))['elements']:
    t=e['tags'];n=t.get('name:en') or t.get('name')
    if n and re.match(r'^[A-Za-z0-9 .\-()\']+$',n) and t.get('place') in ('suburb','neighbourhood','quarter'): PL.append((e['lon'],e['lat'],n,t.get('place'),t.get('name:bn') or (t.get('name') if not re.match(r'^[A-Za-z]',t.get('name','')) else '')))
F=[]
for (nm,c),gs in P.items():
    g=unary_union(gs).buffer(0)
    th=max(TH,key=lambda t:t[1].intersection(g).area)[0]
    m=re.match(r'Ward No-(\d+)',nm)
    if m:
        k=int(m.group(1));kind='ward'
        if k==98: en='Dhaka Cantonment';kind='cantonment'
        else: en='Ward %d'%k
    else: en=nm;kind='union';k=None
    # hint: suburb names inside, nearest to centroid
    ins=[p for p in PL if g.contains(Point(p[0],p[1]))]
    ins.sort(key=lambda p:(p[3]!='suburb',g.centroid.distance(Point(p[0],p[1]))))
    hint=', '.join(dict.fromkeys(p[2] for p in ins[:2])) if ins else ''
    F.append(dict(id=('w%02d'%k if kind=='ward' else re.sub(r'\W','',nm.lower())[:10]),en=en,kind=kind,num=k,hint=hint,cc=c,th=th,g=g,km2=g.area*111320*101900/1e6))
print(collections.Counter(f['kind'] for f in F),collections.Counter(f['cc'] for f in F))
print('coverage',round(unary_union([f['g'] for f in F]).area/U.area,4))
def zon(path):
    with rasterio.open(path) as src:
        out=[]
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True)
            out.append(float(a[m].sum()))
        return out
p25=zon(R+'wp2025.tif');p20=zon(R+'wp2020.tif')
print('pop 2025',round(sum(p25)),'2020',round(sum(p20)))
rw=[(float(x['latitude']),float(x['longitude']),float(x['rwi'])) for x in csv.DictReader(open(R+'rwi.csv')) if 23.55<float(x['latitude'])<24.0 and 90.2<float(x['longitude'])<90.65]
RT=cKDTree(np.array([(a,b) for a,b,_ in rw]));RV=np.array([v for *_,v in rw]);print('rwi tiles',len(rw))
with rasterio.open(R+'wp2025.tif') as src:
    for f,a25,a20 in zip(F,p25,p20):
        win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr_=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr_,invert=True)
        ii,jj=np.nonzero(m&(a>0))
        if len(ii):
            xs,ys=rasterio.transform.xy(tr_,ii,jj);_,kk=RT.query(np.c_[ys,xs]);w=a[ii,jj];f['rwi']=float((RV[kk]*w).sum()/w.sum())
        else:
            p=f['g'].representative_point();_,kk=RT.query([p.y,p.x]);f['rwi']=float(RV[kk])
        f['p25']=a25;f['p20']=a20
F.sort(key=lambda f:(f['kind']!='ward',f['num'] or 0,f['en']))
fc=dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in f.items() if k!='g'},geometry=mapping(f['g'].simplify(0.00004,preserve_topology=True))) for f in F])
json.dump(fc,open(W+'areas.json','w'),ensure_ascii=False)
L=collections.defaultdict(float)
for f in F: L[f['cc']]+=f['p25']
print(dict(L),'under 1000',[f['en'] for f in F if f['p25']<1000])
for f in F[:200]: print(f['id'],f['en'],'|',f['hint'],'|',f['th'],f['cc'],round(f['p25']),round(f['km2'],2))
