# Karachi union councils (178 UCs in 18 towns + 6 cantonments; Alhasan Systems UC boundaries, HDX, CC0),
# WorldPop R2025A 2020/2025 constrained residents and Meta Relative Wealth Index per UC.
import shapefile,json,re,collections,csv,sys,numpy as np,rasterio,rasterio.features
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
R='/tmp/kar/raw/';W='/tmp/kar/work/'
r=shapefile.Reader(R+'uc/Adminbdy Shapefile/Union_Council.shp')
TOWN={'Gulbarg Town':'Gulberg Town','Liaqatabad Town':'Liaquatabad Town','New Karachi Town':'New Karachi Town','North Nazimabad Town':'North Nazimabad Town','Gulshan E Iqbal Town':'Gulshan-e-Iqbal Town','Jamshed Town':'Jamshed Town','Layari':'Lyari Town','Saddar Town':'Saddar Town','Baldia Town':'Baldia Town','Kiamari Town':'Keamari Town','Orangi Town':'Orangi Town','Site Town':'SITE Town','Korangi Town':'Korangi Town','Landi Town':'Landhi Town','Shah Faisal Town':'Shah Faisal Town','Bin Qasim Town':'Bin Qasim Town','Gadap Town':'Gadap Town','Malir Town':'Malir Town'}
# 2023 census district each old town now mostly lies in (for the district filter); cantonments listed separately
DIST={'Gulberg Town':'Central','Liaquatabad Town':'Central','New Karachi Town':'Central','North Nazimabad Town':'Central','Gulshan-e-Iqbal Town':'East','Jamshed Town':'East','Saddar Town':'South','Lyari Town':'South','Baldia Town':'Keamari','Keamari Town':'Keamari','SITE Town':'Keamari','Orangi Town':'West','Korangi Town':'Korangi','Landhi Town':'Korangi','Shah Faisal Town':'Korangi','Bin Qasim Town':'Malir','Gadap Town':'Malir','Malir Town':'Malir'}
def clean(n):
    n=re.sub(r'^\s*u\.?c\.?\s*-?\s*\d+\s*[-:]?\s*','',n.strip(),flags=re.I).strip(' -')
    n=re.sub(r'\s+',' ',n)
    return ' '.join(w if (w.isupper() and len(w)<=4) else w[:1].upper()+w[1:] for w in n.split(' '))
F=[]
for sr in r.iterShapeRecords():
    b=sr.shape.bbox
    if not (b[0]>66.5 and b[2]<67.7 and b[1]>24.6 and b[3]<25.7): continue
    p=sr.record;t=p['TEHSIL']
    if p['DISTRICT']=='Lasbela': continue
    g=shape(sr.shape.__geo_interface__).buffer(0)
    if 'Cantonment' in t:
        town='Cantonments';nm=t;no=0;dist='Cantonment'
    else:
        town=TOWN[t];m=re.match(r'\s*u\.?c\.?\s*-?\s*(\d+)',p['UC'],re.I);no=int(m.group(1)) if m else 0
        nm=clean(p['UC']) or ('UC %d'%no);dist=DIST[town]
    F.append(dict(town=town,dist=dist,no=no,en=nm,raw=p['UC'],g=g))
F.sort(key=lambda f:(f['town'],f['no'],f['en']))
for i,f in enumerate(F): f['id']='u%03d'%(i+1)
c=collections.Counter(f['en'] for f in F)
for f in F:
    if c[f['en']]>1: f['en']+=' ('+f['town'].replace(' Town','')+')'
    f['km2']=f['g'].area*111320*101000/1e6
print(len(F),round(sum(f['km2'] for f in F)))
def zon(path):
    out=[]
    with rasterio.open(path) as src:
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True)
            out.append(float(a[m].sum()))
    return out
p25=zon(R+'wpfull2025.tif');p20=zon(R+'wpfull2020.tif')
print('pop 2025',round(sum(p25)),'2020',round(sum(p20)))
rw=[(float(x['latitude']),float(x['longitude']),float(x['rwi'])) for x in csv.DictReader(open(R+'rwi.csv')) if 24.6<float(x['latitude'])<25.7 and 66.5<float(x['longitude'])<67.7]
from scipy.spatial import cKDTree
RT=cKDTree(np.array([(a,b) for a,b,_ in rw]));RV=np.array([v for *_,v in rw]);print('rwi tiles',len(rw))
with rasterio.open(R+'wpfull2025.tif') as src:
    for f,a25,a20 in zip(F,p25,p20):
        win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
        a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0;tr_=src.window_transform(win)
        m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr_,invert=True)
        ii,jj=np.nonzero(m&(a>0))
        if len(ii):
            xs,ys=rasterio.transform.xy(tr_,ii,jj);_,k=RT.query(np.c_[ys,xs]);w=a[ii,jj];f['rwi']=float((RV[k]*w).sum()/w.sum())
        else:
            pt=f['g'].representative_point();_,k=RT.query([pt.y,pt.x]);f['rwi']=float(RV[k])
        f['p25']=a25;f['p20']=a20
fc=dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in f.items() if k!='g'},geometry=mapping(f['g'].simplify(0.00004,preserve_topology=True))) for f in F])
json.dump(fc,open(W+'areas.json','w'),ensure_ascii=False)
L=collections.defaultdict(float)
for f in F: L[f['dist']]+=f['p25']
print({k:round(v) for k,v in L.items()})
print('under 1000',[(f['en'],round(f['p25'])) for f in F if f['p25']<1000])
for f in F[::12]: print(f['id'],f['town'],f['no'],f['en'],'|',f['raw'],round(f['p25']),round(f['km2'],1))
