# Khartoum State study area = its 7 localities (OCHA COD-AB SDN admin2, 2020 boundaries, release of 18 Dec 2026).
# No open neighbourhood (hay) or administrative-unit boundaries exist for the whole state, so the map uses equal hexagons made for it:
# H3 resolution 7 (about 5.2 km², 1.4 km across a side) clipped to each locality. Hexagon pieces with under 1,000 WorldPop residents
# are joined into one "rest of <locality>" area per locality (shown, not ranked). Each hexagon is named after the nearest
# OpenStreetMap place point (suburb, neighbourhood, quarter, town, village) nearest its middle; repeats are numbered (1), (2) from north to south.
import json,re,collections,numpy as np,rasterio,rasterio.features,h3
from shapely.geometry import shape,mapping,Point,Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
R='/tmp/khr/raw/';W='/tmp/khr/work/'
LOC=[f for f in json.load(open(R+'cod/sdn_admin2.geojson'))['features'] if f['properties']['adm1_pcode']=='SDN.001']
EN={'Jebel Awlia':'Jebel Awliya','Um Bada':'Um Badda','Bahri':'Bahri (Khartoum North)','Sharg An Neel':'East Nile','Karrari':'Karari','Um Durman':'Omdurman','Khartoum':'Khartoum'}
O=json.load(open(R+'osm.json'))['pl']
KEEP={'city':0,'town':1,'suburb':2,'quarter':3,'neighbourhood':3,'village':4}
def nm(t):
    n=t.get('name') or ''
    en=t.get('name:en') or (n if re.match(r'^[A-Za-z]',n) else '')
    ar=t.get('name:ar') or (n if re.search(r'[\u0600-\u06ff]',n) else '')
    return (en or '').strip(),(ar or '').strip()
PL=[]
for p in O:
    if p['t'].get('place') not in KEEP: continue
    en,ar=nm(p['t'])
    if en: PL.append((Point(p['lo'],p['la']),en,ar,KEEP[p['t']['place']]))
# Central Khartoum has no OpenStreetMap place point; one is added for this map so the hexagons there are not named after Khartoum 2.
PL.append((Point(32.530,15.603),'Khartoum city centre','وسط الخرطوم',0))
PT=STRtree([p[0] for p in PL])
src=rasterio.open(R+'wp2025.tif');src20=rasterio.open(R+'wp2020.tif')
def zon(s,g):
    win=rasterio.windows.from_bounds(*g.bounds,transform=s.transform).round_offsets().round_lengths()
    if win.width<1 or win.height<1: return 0.0
    a=s.read(1,window=win,boundless=True,fill_value=0).astype(float);a[a<0]=0
    m=rasterio.features.geometry_mask([mapping(g)],a.shape,s.window_transform(win),invert=True)
    return float(a[m].sum())
F=[]
for L in LOC:
    lg=shape(L['geometry']).buffer(0);ln=EN[L['properties']['adm2_name']];lar=L['properties']['adm2_name1']
    cells=h3.geo_to_cells(h3.geo_to_h3shape(mapping(lg)) if hasattr(h3,'geo_to_h3shape') else mapping(lg),7)
    # include boundary hexes too
    ring=set()
    for c in cells: ring.update(h3.grid_disk(c,1))
    rest=[]
    for c in ring:
        hp=Polygon([(lo,la) for la,lo in h3.cell_to_boundary(c)])
        g=hp.intersection(lg)
        if g.geom_type=='GeometryCollection': g=unary_union([x for x in g.geoms if x.geom_type in ('Polygon','MultiPolygon')])
        if g.is_empty or g.area<1e-7: continue
        pop=zon(src,g)
        if pop<1000: rest.append(g);continue
        # name
        ins=[PL[i] for i in PT.query(g) if g.contains(PL[i][0])]
        ins.sort(key=lambda p:g.centroid.distance(p[0]))
        if ins: main=ins[0];hint=', '.join(dict.fromkeys(p[1] for p in ins[1:3] if p[1]!=main[1]));near=False
        else:
            i=PT.nearest(g.centroid);main=PL[i];hint='';near=True
        F.append(dict(loc=ln,locar=lar,g=g,en=main[1],ar=main[2],near=near,hint=hint,p25=pop,p20=zon(src20,g),kind='hex',h3=c))
    rg=unary_union(rest).buffer(0)
    F.append(dict(loc=ln,locar=lar,g=rg,en='Rest of '+ln,ar='',near=False,hint='',p25=zon(src,rg),p20=zon(src20,rg),kind='rest',h3=''))
for f in F: f['km2']=f['g'].area*111320*107300/1e6
# unique names: number repeats within a locality
cnt=collections.Counter((f['loc'],f['en']) for f in F if f['kind']=='hex');k2=collections.Counter()
F.sort(key=lambda f:(f['loc'],f['kind']=='rest',-f['g'].centroid.y,f['g'].centroid.x))
for f in F:
    if f['kind']=='hex':
        base=f['en']
        if cnt[(f['loc'],f['en'])]>1:
            k2[(f['loc'],f['en'])]+=1;base+=' (%d)'%k2[(f['loc'],f['en'])]
        f['name']=base
    else: f['name']=f['en']
for i,f in enumerate(F): f['id']='a%03d'%(i+1)
print('areas',len(F),collections.Counter(f['loc'] for f in F))
print('pop',round(sum(f['p25'] for f in F)),round(sum(f['p20'] for f in F)),'rest',round(sum(f['p25'] for f in F if f['kind']=='rest')))
print('named inside',sum(1 for f in F if f['kind']=='hex' and not f['near']),'near',sum(1 for f in F if f['near']))
json.dump(dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in f.items() if k!='g'},geometry=mapping(f['g'].simplify(0.00015,preserve_topology=True))) for f in F]),open(W+'areas.json','w'),ensure_ascii=False)
for f in sorted(F,key=lambda f:-f['p25'])[:25]: print(f['id'],f['loc'],f['name'],'|',f['ar'],'|',f['hint'],round(f['p25']),round(f['km2'],1))
