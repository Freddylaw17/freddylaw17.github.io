# Baghdad units: City of Baghdad (Amanat Baghdad, OSM admin_level 5). Units = OSM mahallas (admin_level 9, clipped to the city);
# city land not covered by a mahalla = leftover pieces split by OSM quarter (hay, admin_level 8) then by subdistrict (admin_level 7).
# Group (filter) = OSM district (qadha, admin_level 6). Residents WorldPop R2025A 2020/2025 constrained 100 m.
import json,re,collections,numpy as np,rasterio,rasterio.features
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
R='/tmp/bg/raw/';W='/tmp/bg/work/'
a=json.load(open(R+'bgadm/bgadm.geojson'))['features']
P=[(f['properties']['tags'],shape(f['geometry']).buffer(0)) for f in a if f['geometry']['type'] in('Polygon','MultiPolygon')]
KM=lambda g:g.area*111.32*93.2
city=[g for t,g in P if t.get('admin_level')=='5'][0]
QEN={'حي الشعب':'Hay Al-Shaab','حي اجنادين':'Hay Ajnadin','حي الجنيد':'Hay Al-Junaid','ام الكبر':'Umm Al-Kubar','حي اشبيلية':'Hay Ishbiliya','حي الامانة':'Hay Al-Amana','حي الخورنق':'Hay Al-Khawarnaq','حي الحضر':'Hay Al-Hadhar','حي الجمهورية':'Hay Al-Jumhuriya','مقاطعة 7':'Muqata 7','مكاسب':'Makasib','حي الفجر':'Hay Al-Fajr','حي الجنينة':'Hay Al-Jinena','حي اور':'Hay Ur','حي التجار':'Hay Al-Tujjar','حي المتنبي':'Hay Al-Mutanabbi','حي الصدر الاولى':'Sadr City (first)','حي الصدر الثاني':'Sadr City (second)','مقاطعة 12':'Muqata 12','حي البيضاء':'Hay Al-Baidha','حي الجزيرة':'Hay Al-Jazira','حي الجزائر':'Hay Al-Jazair','حي زبيدة':'Hay Zubaida','حي الكرخ':'Hay Al-Karkh','حي الثعالبة':'Hay Al-Tha\'aliba','حي الجنائن':'Hay Al-Janain','حي البساتين':'Hay Al-Basatin','حي العلوم':'Hay Al-Uloom','مقاطعة الجديدة':'Muqata Al-Jadida','سويب':'Suwaib','Nile':'Hay Al-Nil','Tunis':'Hay Tunis','Maghreb':'Hay Al-Maghreb'}
def qname(t):
    n=t.get('name','');e=t.get('name:en') or ''
    if n in QEN: return QEN[n]
    if e in QEN: return QEN[e]
    return e or n
Q=[(qname(t),t.get('name',''),g) for t,g in P if t.get('admin_level')=='8' and city.contains(g.representative_point())]
S7=[(t.get('name:en') or t.get('name'),t.get('name',''),g) for t,g in P if t.get('admin_level')=='7']
D6=[(re.sub(r' District$','',t.get('name:en') or t.get('name')),t.get('name',''),g) for t,g in P if t.get('admin_level')=='6' and KM(g.intersection(city))>1]
def best(g,L):
    o=[(x[2].intersection(g).area,x) for x in L];o.sort(key=lambda z:-z[0])
    return o[0][1] if o and o[0][0]>0 else None
F=[]
for t,g in P:
    if t.get('admin_level')!='9' or not city.contains(g.representative_point()): continue
    g=g.intersection(city).buffer(0)
    m=re.search(r'(\d+)',t.get('name',''));no=int(m.group(1)) if m else 0
    q=best(g,Q);F.append(dict(no=no,en=('Mahalla %d'%no if no else (t.get('name:en') or t.get('name'))),ar=t.get('name',''),q=q[0] if q else '',qar=q[1] if q else '',g=g,kind='m'))
u9=unary_union([f['g'] for f in F]);rest=city.difference(u9.buffer(0.00005)).buffer(-0.00005)
pieces=[]
for nm,nar,g in Q:
    x=g.intersection(rest)
    if KM(x)>0.3: pieces.append((nm,nar,x));rest=rest.difference(g)
for nm,nar,g in S7:
    x=g.intersection(rest)
    if KM(x)>0.3: pieces.append(('Rest of '+re.sub(r' Subdistrict$','',nm),nar,x));rest=rest.difference(g)
print('unassigned km2',round(KM(rest),2))
for nm,nar,x in pieces: F.append(dict(no=0,en=nm,ar=nar,q=nm,qar=nar,g=x.buffer(0),kind='p'))
for f in F:
    d=best(f['g'],D6);f['dist']=d[0] if d else 'Other';f['dar']=d[1] if d else ''
    f['km2']=KM(f['g'])
c=collections.Counter(f['en'] for f in F)
for f in F:
    if c[f['en']]>1: f['en']+=' ('+f['dist']+')'
F.sort(key=lambda f:(f['dist'],f['kind'],f['no'],f['en']))
for i,f in enumerate(F): f['id']='b%03d'%(i+1)
print(len(F),round(sum(f['km2'] for f in F)),collections.Counter(f['dist'] for f in F))
def zon(path):
    out=[]
    with rasterio.open(path) as src:
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,src.window_transform(win),invert=True,all_touched=False)
            out.append(float(a[m].sum()))
    return out
p25=zon(R+'wpfull2025.tif');p20=zon(R+'wpfull2020.tif')
for f,a,b in zip(F,p25,p20): f['p25']=a;f['p20']=b
print('pop 2025',round(sum(p25)),'2020',round(sum(p20)),'in pieces',round(sum(f['p25'] for f in F if f['kind']=='p')))
fc=dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in f.items() if k!='g'},geometry=mapping(f['g'].simplify(0.00003,preserve_topology=True))) for f in F])
json.dump(fc,open(W+'areas.json','w'),ensure_ascii=False)
L=collections.defaultdict(float)
for f in F: L[f['dist']]+=f['p25']
print({k:round(v) for k,v in L.items()})
print('under 1000',sum(1 for f in F if f['p25']<1000))
for f in F[::25]: print(f['id'],f['dist'],f['en'],'|',f['q'],round(f['p25']),round(f['km2'],2))
