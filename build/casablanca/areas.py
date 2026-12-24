# Greater Casablanca (the former Grand Casablanca region): Préfecture de Casablanca (16 arrondissements + Méchouar),
# Préfecture de Mohammédia, Provinces of Nouaceur and Médiouna = 33 areas (OSM). Groups: 8 préfectures d'arrondissements + 3.
# Residents = WorldPop R2025A constrained 100 m 2025 and 2020; wealth = Meta RWI weighted by residents.
import pickle,json,csv,numpy as np,rasterio,rasterio.features
from shapely.geometry import mapping
from shapely.ops import unary_union
from scipy.spatial import cKDTree
d=pickle.load(open('/tmp/cas/work/osmgeo.pkl','rb'))
A={a['id']:a for a in d['adm']}
PREF={2523504:'Casablanca',2523506:'Mohammédia',2523535:'Nouaceur',2523505:'Médiouna'}
PG={k:A[k]['g'].buffer(0) for k in PREF}
PA=[a for a in d['adm'] if a['lv']=='9']
def nm(a): 
    s=a['fr'] or a['n']
    for p in ["Arrondissement d'","Arrondissement de ","Arrondissement du ","Arrondissement des ","Préfecture d'arrondissements de ","Préfecture d'arrondissements d'","Préfecture d’arrondissements ","Préfecture d'arrondissement d'","Préfecture d'arrondissement de "]:
        if s.startswith(p): s=s[len(p):]
    return {'Aïn-Chock':'Aïn Chock','Roches noires':'Roches Noires'}.get(s,s)
U=[]
for a in d['adm']:
    pt=a['g'].representative_point()
    pk=next((k for k,g in PG.items() if g.contains(pt)),None)
    if not pk: continue
    if pk==2523504 and (a['lv']=='10' or a['id']==4748610): U.append((a,pk))
    elif pk!=2523504 and a['lv']=='8': U.append((a,pk))
F=[]
for a,pk in U:
    g=a['g'].buffer(0).intersection(PG[pk]);pt=g.representative_point()
    if pk==2523504:
        pa=next((x for x in PA if x['g'].buffer(0).contains(pt)),None)
        grp=nm(pa) if pa else 'Casablanca-Anfa'
        grp={'Casablanca-Anfa':'Casablanca-Anfa'}.get(grp,grp)
    else: grp=PREF[pk]
    n=nm(a)
    F.append(dict(id='a%d'%a['id'],code=str(a['id']),n=n,ar=(a['ar'] or '').replace('مقاطعة ',''),da=grp,pref=PREF[pk],g=g,km2=g.area*111320*93000/1e6))
F.sort(key=lambda f:(f['pref']!='Casablanca',f['da'],f['n']))
def zon(path):
    out=[]
    with rasterio.open(path) as src:
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True)
            out.append(float(a[m].sum()))
    return out
p25=zon('/tmp/cas/raw/wp2025.tif');p20=zon('/tmp/cas/raw/wp2020.tif')
rw=[(float(x['latitude']),float(x['longitude']),float(x['rwi'])) for x in csv.DictReader(open('/tmp/cas/raw/rwi.csv')) if 33.2<float(x['latitude'])<34 and -8.1<float(x['longitude'])<-7.0]
RT=cKDTree(np.array([(a,b) for a,b,_ in rw]));RV=np.array([v for *_,v in rw])
with rasterio.open('/tmp/cas/raw/wp2025.tif') as src:
    for f,a25,a20 in zip(F,p25,p20):
        win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr,invert=True)
        ii,jj=np.nonzero(m&(a>0));xs,ys=rasterio.transform.xy(tr,ii,jj);_,k=RT.query(np.c_[ys,xs]);w=a[ii,jj]
        f['rwi']=float((RV[k]*w).sum()/w.sum());f['p25']=a25;f['p20']=a20
pickle.dump(F,open('/tmp/cas/work/areas.pkl','wb'))
print(len(F),'pop25',round(sum(p25)),'pop20',round(sum(p20)),'km2',round(sum(f['km2'] for f in F)))
import collections;print(collections.Counter(f['da'] for f in F))
for f in F: print(f['n'],'|',f['da'],round(f['p25']),round(f['p20']),round(f['km2'],1),round(f['rwi'],2))
