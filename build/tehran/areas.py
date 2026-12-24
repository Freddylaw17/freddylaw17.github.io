# Tehran units: City of Tehran (OSM admin_level 7 "شهر تهران", Tehran Municipality). Units = OSM neighbourhoods (mahalleh, admin_level 11), clipped to the city;
# city land not covered = leftover pieces by OSM sub-district (nahiyeh, admin_level 10). Group = the 22 municipal districts (mantaqeh, admin_level 9).
# Residents WorldPop R2025A 2020/2025 constrained 100 m.
import json,re,collections,numpy as np,rasterio,rasterio.features
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
R='/tmp/te/raw/';W='/tmp/te/work/'
a=json.load(open(R+'teadm/teadm.geojson'))['features']
P=[(f['properties']['tags'],shape(f['geometry']).buffer(0)) for f in a if f['geometry']['type'] in('Polygon','MultiPolygon')]
KM=lambda g:g.area*111.32*90.4
city=[g for t,g in P if t.get('admin_level')=='7' and t.get('name')=='شهر تهران'][0]
FD=str.maketrans('۰۱۲۳۴۵۶۷۸۹','0123456789')
D9=[]
for t,g in P:
    if t.get('admin_level')=='9' and city.contains(g.representative_point()):
        n=int(re.search(r'\d+',t.get('name','').translate(FD)).group(0));D9.append((n,g))
N10=[]
for t,g in P:
    if t.get('admin_level')=='10' and city.contains(g.representative_point()): N10.append((t.get('name','').translate(FD),g))
def best(g,L):
    o=[(x[-1].intersection(g).area,x) for x in L];o.sort(key=lambda z:-z[0])
    return o[0][1] if o and o[0][0]>0 else None
def tidy(e):
    e=re.sub(r'\s+',' ',e).strip()
    return e[:1].upper()+e[1:] if e else e
FIX={'لشکر غربی':'West Lashkar','یافت آباد شمالی':'North Yaft Abad','یافت آباد جنوبی':'South Yaft Abad','ملک آباد':'Malek Abad','کوهک':'Kouhak','ده نارمک':'Deh-e Narmak','شهرک قائم':'Shahrak-e Ghaem','قائم چیتگر':'Ghaem Chitgar','جمال‌زاده':'Jamalzadeh','کوی نصر مهرآباد':'Kuy-e Nasr Mehrabad','شهرک انصار':'Shahrak-e Ansar'}
F=[]
for t,g in P:
    if t.get('admin_level')!='11' or not city.contains(g.representative_point()): continue
    g=g.intersection(city).buffer(0)
    if KM(g)<0.01: continue
    F.append(dict(en=FIX.get(t.get('name','')) or tidy(t.get('name:en') or ''),fa=t.get('name',''),g=g,kind='m'))
u=unary_union([f['g'] for f in F]);rest=city.difference(u.buffer(0.00005)).buffer(-0.00005)
for nm,g in N10:
    x=g.intersection(rest)
    if KM(x)>0.3: F.append(dict(en='',fa=nm,g=x.buffer(0),kind='p'));rest=rest.difference(g)
print('unassigned km2',round(KM(rest),2))
for f in F:
    d=best(f['g'],D9);f['dist']='District %d'%d[0] if d else 'Other';f['dno']=d[0] if d else 99
    f['km2']=KM(f['g'])
    if f['kind']=='p':
        m=re.search(r'\d+',f['fa']);f['en']='Rest of sub-district %s'%(m.group(0) if m else '')
    if not f['en']: f['en']=f['fa']
print('no english name',[f['fa'] for f in F if f['en']==f['fa']])
c=collections.Counter(f['en'] for f in F)
for f in F:
    if c[f['en']]>1: f['en']+=' ('+f['dist']+')'
F.sort(key=lambda f:(f['dno'],f['kind'],f['en']))
for i,f in enumerate(F): f['id']='t%03d'%(i+1)
print(len(F),round(sum(f['km2'] for f in F)),collections.Counter(f['kind'] for f in F))
def zon(path):
    out=[]
    with rasterio.open(path) as src:
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True,all_touched=False)
            out.append(float(a[m].sum()))
    return out
p25=zon(R+'wp2025.tif');p20=zon(R+'wp2020.tif')
for f,a_,b_ in zip(F,p25,p20): f['p25']=a_;f['p20']=b_
print('pop 2025',round(sum(p25)),'2020',round(sum(p20)))
fc=dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in f.items() if k!='g'},geometry=mapping(f['g'].simplify(0.00003,preserve_topology=True))) for f in F])
json.dump(fc,open(W+'areas.json','w'),ensure_ascii=False)
L=collections.defaultdict(float)
for f in F: L[f['dist']]+=f['p25']
print({k:round(v) for k,v in sorted(L.items(),key=lambda z:int(z[0].split()[-1]) if z[0]!='Other' else 99)})
print('under 1000',sum(1 for f in F if f['p25']<1000))
for f in F[::30]: print(f['id'],f['dist'],f['en'],'|',f['fa'],round(f['p25']),round(f['km2'],2))
