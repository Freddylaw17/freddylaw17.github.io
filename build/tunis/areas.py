# Grand Tunis (governorates of Tunis, Ariana, Ben Arous, La Manouba): imadas (OSM admin_level 6) grouped in delegations
# (admin_level 5) and governorates (admin_level 4). Parts of a delegation not covered by an OSM imada are added as one
# "rest of" piece so the whole area is covered. Residents = WorldPop R2025A constrained 100 m 2025 and 2020;
# wealth = Meta RWI (2.4 km tiles) weighted by residents.
import pickle,csv,re,numpy as np,rasterio,rasterio.features
from shapely.geometry import mapping
from shapely.ops import unary_union
from scipy.spatial import cKDTree
d=pickle.load(open('/tmp/tun/work/osmgeo.pkl','rb'))
GOV={'Gouvernorat Tunis':'Tunis','Gouvernorat Ariana':'Ariana','Gouvernorat Ben Arous':'Ben Arous','Gouvernorat La Manouba':'Manouba'}
G=[dict(n=GOV[a['fr']],g=a['g'].buffer(0)) for a in d['adm'] if a['lv']=='4' and a['fr'] in GOV]
U=unary_union([g['g'] for g in G])
clean=lambda s:re.sub(r'[\u202a-\u202e]','',s or '').strip()
def dn(a):
    s=clean(a['fr'] or a['n']);s=re.sub(r'^Délégation (de )?','',s);return s
DL=[dict(n=dn(a),ar=clean(a['ar']),g=a['g'].buffer(0).intersection(U)) for a in d['adm'] if a['lv']=='5' and U.contains(a['g'].representative_point())]
for x in DL: x['gov']=next(g['n'] for g in G if g['g'].contains(x['g'].representative_point()))
IM=[a for a in d['adm'] if a['lv']=='6' and U.contains(a['g'].representative_point())]
F=[];seen={}
for a in IM:
    g=a['g'].buffer(0).intersection(U);pt=g.representative_point()
    de=next((x for x in DL if x['g'].contains(pt)),None)
    if de is None: print('no deleg',a['fr'] or a['n']);continue
    nm=clean(a['fr'] or a['n']);nm=re.sub(r'^(Imada|Secteur) (de )?','',nm)
    F.append(dict(n=nm,ar=clean(a['ar']),de=de['n'],gov=de['gov'],g=g))
for de in DL:
    mine=[f['g'] for f in F if f['de']==de['n']]
    rest=de['g'].difference(unary_union(mine)) if mine else de['g']
    parts=[p for p in getattr(rest,'geoms',[rest]) if p.area*111320*99600/1e6>0.3]
    if parts:
        g=unary_union(parts)
        F.append(dict(n=(de['n']+' (rest)') if mine else de['n'],ar='',de=de['n'],gov=de['gov'],g=g))
F.sort(key=lambda f:(f['gov'],f['de'],f['n']))
GC={'Tunis':'11','Ariana':'12','Ben Arous':'13','Manouba':'14'}
cnt={}
for f in F:
    cnt[f['gov']]=cnt.get(f['gov'],0)+1;f['code']=GC[f['gov']]+'%03d'%cnt[f['gov']];f['id']='t'+f['code']
    f['km2']=f['g'].area*111320*np.cos(np.radians(36.8))*111320/1e6
    f['da']=f['de']
def zon(path):
    out=[]
    with rasterio.open(path) as src:
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True,all_touched=False)
            out.append(float(a[m].sum()))
    return out
p25=zon('/tmp/tun/raw/wp2025.tif');p20=zon('/tmp/tun/raw/wp2020.tif')
rw=[(float(x['latitude']),float(x['longitude']),float(x['rwi'])) for x in csv.DictReader(open('/tmp/tun/raw/rwi.csv')) if 36.2<float(x['latitude'])<37.4 and 9.3<float(x['longitude'])<10.8]
RT=cKDTree(np.array([(a,b) for a,b,_ in rw]));RV=np.array([v for *_,v in rw])
with rasterio.open('/tmp/tun/raw/wp2025.tif') as src:
    for f,a25,a20 in zip(F,p25,p20):
        f['p25']=a25;f['p20']=a20
        win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr,invert=True)
        ii,jj=np.nonzero(m&(a>0))
        if not len(ii): f['rwi']=None;continue
        xs,ys=rasterio.transform.xy(tr,ii,jj);_,k=RT.query(np.c_[ys,xs]);w=a[ii,jj]
        f['rwi']=float((RV[k]*w).sum()/w.sum())
pickle.dump(F,open('/tmp/tun/work/areas.pkl','wb'))
import collections
print(len(F),'pop25',round(sum(p25)),'pop20',round(sum(p20)),'km2',round(sum(f['km2'] for f in F)))
print(collections.Counter(f['gov'] for f in F),len(DL))
print({g:round(sum(f['p25'] for f in F if f['gov']==g)) for g in GC})
print([ (f['n'],round(f['km2'],1)) for f in F if 'rest' in f['n'] or f['ar']==''][:40])
for f in sorted(F,key=lambda f:-f['p25'])[:8]: print(f['n'],f['de'],round(f['p25']),f['rwi'] and round(f['rwi'],2))
