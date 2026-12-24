# Niamey Capital District: 5 arrondissements communaux (OSM admin_level 6). Areas = OSM quartier polygons (admin_level 8,
# plus Talladjé, ORTN, Kongou Tessam) where mapped; elsewhere Voronoi cells around OSM place nodes (suburb, neighbourhood,
# quarter, village, hamlet), clipped to their arrondissement. Residents = WorldPop R2025A constrained 100 m 2025/2020;
# wealth = Meta RWI weighted by residents.
import pickle,json,csv,re,collections,numpy as np,rasterio,rasterio.features
from shapely.geometry import mapping,Point,MultiPoint
from shapely.ops import unary_union,voronoi_diagram
from scipy.spatial import cKDTree
d=pickle.load(open('/tmp/nia/work/osmgeo.pkl','rb'))
NI=[a for a in d['adm'] if a['lv']=='4' and a['n']=='Niamey'][0]['g'].buffer(0)
AR=[a for a in d['adm'] if a['lv']=='6' and NI.buffer(0.001).contains(a['g'].representative_point())]
for a in AR: a['g']=a['g'].buffer(0).intersection(NI);a['k']=re.sub(r'.*Niamey\s*','',a['n']).strip()
ROM={'1':'Niamey I','2':'Niamey II','3':'Niamey III','4':'Niamey IV','5':'Niamey V'}
def arr(pt): return next((ROM[a['k']] for a in AR if a['g'].contains(pt)),None)
FIX=[a for a in d['adm'] if (a['lv']=='8' or a['n'] in ('Talladjé','ORTN','Kongou Tessam')) and NI.contains(a['g'].representative_point())]
used=None;F=[]
for a in sorted(FIX,key=lambda a:a['g'].area):  # small first; later ones lose overlaps
    g=a['g'].buffer(0).intersection(NI)
    if used is not None: g=g.difference(used)
    if g.area<1e-6: continue
    used=g if used is None else used.union(g)
    F.append(dict(n=a['n'],g=g,kind='osm'))
FIXU=used
pl=json.load(open('/tmp/nia/work/places.json'))
S=[]
for p in pl:
    t=p['t'];nm=t.get('name:fr') or t.get('name')
    if not nm or t.get('place') not in ('suburb','neighbourhood','quarter','village','hamlet'): continue
    pt=Point(p['lo'],p['la'])
    if not NI.contains(pt) or FIXU.contains(pt): continue
    if any(s[0]==nm and s[1].distance(pt)<0.01 for s in S): continue
    S.append((nm,pt))
print('fixed',len(F),'seeds',len(S))
vor=voronoi_diagram(MultiPoint([s[1] for s in S]),envelope=NI.buffer(0.1))
REST=NI.difference(FIXU)
for cell in vor.geoms:
    s=next(s for s in S if cell.contains(s[1]))
    ar=arr(s[1]);A=next(a['g'] for a in AR if ROM[a['k']]==ar)
    g=cell.intersection(REST).intersection(A)
    # keep only the piece holding the seed; strays go to their neighbour below
    parts=list(getattr(g,'geoms',[g]))
    keep=[x for x in parts if x.buffer(1e-9).contains(s[1])] or parts[:1]
    F.append(dict(n=s[0],g=unary_union(keep),kind='vor'))
# leftovers (strays from clipping) join the touching area in the same arrondissement with the longest border
left=REST.difference(unary_union([f['g'] for f in F if f['kind']=='vor']))
for piece in getattr(left,'geoms',[left]):
    if piece.area<1e-8: continue
    ar=arr(piece.representative_point())
    cand=[f for f in F if f['g'].touches(piece) or f['g'].intersects(piece.buffer(1e-6))]
    cand=[f for f in cand if arr(f['g'].representative_point())==ar] or cand
    if cand:
        f=max(cand,key=lambda f:f['g'].intersection(piece.buffer(1e-5)).area);f['g']=f['g'].union(piece)
# names: make duplicates unique
cnt=collections.Counter(f['n'] for f in F)
seen=collections.Counter()
for f in F:
    f['g']=f['g'].buffer(0);f['ar']=arr(f['g'].representative_point())
    if cnt[f['n']]>1: seen[f['n']]+=1;f['n']=f"{f['n']} ({seen[f['n']]})"
    f['km2']=f['g'].area*110900*107900/1e6
F.sort(key=lambda f:(f['ar'],f['n']))
for i,f in enumerate(F): f['id']='q%03d'%(i+1);f['code']='%03d'%(i+1)
def zon(path):
    out=[]
    with rasterio.open(path) as src:
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True,all_touched=False)
            out.append(float(a[m].sum()))
    return out
p25=zon('/tmp/nia/raw/wp2025.tif');p20=zon('/tmp/nia/raw/wp2020.tif')
rw=[(float(x['latitude']),float(x['longitude']),float(x['rwi'])) for x in csv.DictReader(open('/tmp/nia/raw/rwi.csv')) if 13.0<float(x['latitude'])<14 and 1.6<float(x['longitude'])<2.7]
RT=cKDTree(np.array([(a,b) for a,b,_ in rw]));RV=np.array([v for *_,v in rw])
with rasterio.open('/tmp/nia/raw/wp2025.tif') as src:
    for f,a25,a20 in zip(F,p25,p20):
        f['p25']=a25;f['p20']=a20
        win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr,invert=True)
        ii,jj=np.nonzero(m&(a>0))
        if not len(ii): f['rwi']=None;continue
        xs,ys=rasterio.transform.xy(tr,ii,jj);_,k=RT.query(np.c_[ys,xs]);w=a[ii,jj]
        f['rwi']=float((RV[k]*w).sum()/w.sum())
pickle.dump(F,open('/tmp/nia/work/areas.pkl','wb'));pickle.dump(AR,open('/tmp/nia/work/arr.pkl','wb'))
tot=sum(p25)
with rasterio.open('/tmp/nia/raw/wp2025.tif') as src:
    win=rasterio.windows.from_bounds(*NI.bounds,transform=src.transform).round_offsets().round_lengths()
    a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
    m=rasterio.features.geometry_mask([mapping(NI)],a.shape,src.window_transform(win),invert=True);print('district total',round(a[m].sum()),'sum areas',round(tot))
print(len(F),'pop20',round(sum(p20)),'km2',round(sum(f['km2'] for f in F)),round(NI.area*110900*107900/1e6))
print(collections.Counter(f['ar'] for f in F),collections.Counter(f['kind'] for f in F))
for f in sorted(F,key=lambda f:-f['p25'])[:10]: print(f['n'],f['ar'],round(f['p25']),round(f['km2'],1),f['rwi'] and round(f['rwi'],2))
print('small',[ (f['n'],round(f['p25'])) for f in F if f['p25']<1000])
