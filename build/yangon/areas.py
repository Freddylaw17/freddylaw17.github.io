# Yangon City (YCDC area): 33 townships (OCHA/MIMU COD-AB 2024 boundaries) and their wards (OpenStreetMap ward boundaries via
# Overture divisions 2026-12-16); township areas not covered by a mapped ward become "Rest of <township>".
# Residents: Department of Population 2023 township projections from the 2014 census (OCHA COD-PS), shared out by WorldPop R2025A 2025.
import json,re,collections,duckdb,openpyxl,numpy as np,rasterio,rasterio.features
from shapely import wkt
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
R='/tmp/ygn/raw/';W='/tmp/ygn/work/'
CITY=['Ahlone','Bahan','Botahtaung','Dagon','Dagon Myothit (East)','Dagon Myothit (North)','Dagon Myothit (Seikkan)','Dagon Myothit (South)','Dala','Dawbon','Hlaing','Hlaingtharya (East)','Hlaingtharya (West)','Insein','Kamaryut','Kyauktada','Kyeemyindaing','Lanmadaw','Latha','Mayangone','Mingaladon','Mingalartaungnyunt','North Okkalapa','Pabedan','Pazundaung','Sanchaung','Seikgyikanaungto','Shwepyithar','South Okkalapa','Tamwe','Thaketa','Thingangyun','Yankin']
SHOW={'Dagon Myothit (East)':'East Dagon','Dagon Myothit (North)':'North Dagon','Dagon Myothit (Seikkan)':'Dagon Seikkan','Dagon Myothit (South)':'South Dagon','Mingalartaungnyunt':'Mingala Taungnyunt','Kyeemyindaing':'Kyimyindaing','Hlaingtharya (East)':'Hlaingthaya East','Hlaingtharya (West)':'Hlaingthaya West','Kamaryut':'Kamayut','Mingaladon':'Mingaladon','Seikgyikanaungto':'Seikgyikanaungto'}
DIST={'Yangon (East)':'East District','Yangon (West)':'West District','Yangon (North)':'North District','Yangon (South)':'South District'}
T={}
for f in json.load(open(R+'cod/mmr_admin3.geojson'))['features']:
    p=f['properties']
    if p['adm1_srcid']=='MMR013' and p['adm3_name'] in CITY:
        T[p['adm3_name']]=dict(code=p['adm3_srcid'],my=p['adm3_name1'],dist=DIST[p['adm2_name']],g=shape(f['geometry']).buffer(0))
assert len(T)==33,len(T)
ws=openpyxl.load_workbook(R+'pop.xlsx',read_only=True)['mmr_admpop_adm3_2023']
P={r[9]:r[12] for r in ws.iter_rows(values_only=True) if r[5]=='MMR013'}
for k,t in T.items(): t['p23']=P[t['code']]
print('city 2023 projection',sum(t['p23'] for t in T.values()))
rows=duckdb.connect().execute("select name,en,rid,wkt from '"+R+"ovdiv2.parquet' where subtype='microhood'").fetchall()
def nm(en,my):
    en=(en or '').strip()
    m=re.match(r'^(?:No\s*)?\(?\s*(\d+)\s*\)?\s*(Ward)?\s*(.*)$',en,re.I)
    if m: return ('Ward %s %s'%(m.group(1),m.group(3))).strip()
    en=re.sub(r'\s+',' ',en)
    return en or my
F=[];used={k:[] for k in T}
for my,en,rid,w in sorted(rows,key=lambda r:r[2]):
    g=wkt.loads(w).buffer(0);pt=g.representative_point()
    tk=next((k for k,t in T.items() if t['g'].contains(pt)),None)
    if not tk: continue
    g=g.intersection(T[tk]['g'])
    for o in used[tk]: g=g.difference(o)
    if g.is_empty or g.area*111320*106500<2000: continue
    used[tk].append(g)
    F.append(dict(tw=tk,en=nm(en,my),my=my,osm=rid.split('@')[0],g=g))
for k,t in T.items():
    rest=t['g'].difference(unary_union(used[k])) if used[k] else t['g']
    rest=unary_union([q for q in getattr(rest,'geoms',[rest]) if q.area*111320*106500>20000]) if not rest.is_empty else rest
    if not rest.is_empty and rest.area*111320*106500>150000:
        F.append(dict(tw=k,en=('Rest of ' if used[k] else '')+SHOW.get(k,k)+(' Township' if not used[k] else ''),my=t['my'],osm='',g=rest,rest=1))
cnt=collections.Counter((f['tw'],f['en']) for f in F)
seen=collections.Counter()
for f in F:
    if cnt[(f['tw'],f['en'])]>1: seen[(f['tw'],f['en'])]+=1;f['en']+=' (%d)'%seen[(f['tw'],f['en'])]
F.sort(key=lambda f:(SHOW.get(f['tw'],f['tw']),f.get('rest',0),[int(x) if x.isdigit() else x for x in re.split(r'(\d+)',f['en'])]))
for i,f in enumerate(F): f['id']='w%03d'%(i+1);f['km2']=f['g'].area*111320*106500/1e6;f['town']=SHOW.get(f['tw'],f['tw']);f['dist']=T[f['tw']]['dist']
def zon(path):
    out=[]
    with rasterio.open(path) as src:
        for f in F:
            win=rasterio.windows.from_bounds(*f['g'].bounds,transform=src.transform).round_offsets().round_lengths()
            a=src.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
            a=np.repeat(np.repeat(a,5,0),5,1)/25.0;tr=src.window_transform(win)*rasterio.Affine.scale(0.2)  # 20 m sub-cells so small downtown wards get their share
            m=rasterio.features.geometry_mask([mapping(f['g'])],a.shape,tr,invert=True,all_touched=False)
            out.append(float(a[m].sum()))
    return out
w25=zon(R+'wp25.tif');w20=zon(R+'wp20.tif')
# Hlaingthaya East + West are one total in the projection (East 3,435, West 835,618), so share them as one township
grp=lambda k:'Hlaingtharya' if k.startswith('Hlaingtharya') else k
GP=collections.defaultdict(float);GW=collections.defaultdict(float)
for k,t in T.items(): GP[grp(k)]+=t['p23']
for f,a in zip(F,w25): GW[grp(f['tw'])]+=a
for f,a,b in zip(F,w25,w20):
    f['wp25']=a;f['wp20']=b;f['p23']=GP[grp(f['tw'])]*a/GW[grp(f['tw'])] if GW[grp(f['tw'])] else 0
print('units',len(F),'wards',sum(1 for f in F if not f.get('rest')),'rest',sum(1 for f in F if f.get('rest')),'km2',round(sum(f['km2'] for f in F)))
print('pop23',round(sum(f['p23'] for f in F)),'wp25',round(sum(w25)),'wp20',round(sum(w20)))
TT={SHOW.get(k,k):dict(my=t['my'],dist=t['dist'],p23=t['p23'],code=t['code']) for k,t in T.items()}
json.dump(TT,open(W+'townships.json','w'),ensure_ascii=False,indent=0)
fc=dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in f.items() if k not in('g',)},geometry=mapping(f['g'].simplify(0.00003,preserve_topology=True))) for f in F])
json.dump(fc,open(W+'areas.json','w'),ensure_ascii=False)
for f in F[::40]: print(f['id'],f['town'],'|',f['en'],'|',f['my'],round(f['p23']),round(f['km2'],2))
print('small',sorted([(round(f['p23']),f['en'],f['town']) for f in F])[:8])
