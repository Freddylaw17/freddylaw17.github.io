# Areas: Kyiv's 10 raions (OSM admin_level 10) split into neighbourhoods = Voronoi of OSM place=suburb/quarter points inside each raion (NOT official boundaries)
import json,math,re,sys
from shapely.geometry import Polygon,MultiPolygon,Point,LineString,shape,mapping
from shapely.ops import polygonize,unary_union,linemerge
from shapely.ops import voronoi_diagram
from shapely.geometry import MultiPoint
sys.path.insert(0,'/tmp/ky/build');from translit import tr
A=json.load(open('/tmp/ky/raw/adm.json'))['elements']
def relpoly(e):
    ls=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e['members'] if m['type']=='way' and m.get('role') in ('outer','') and m.get('geometry')]
    ps=list(polygonize(unary_union(ls)));return unary_union(ps)
city=[e for e in A if e['id']==421866][0];CITY=relpoly(city).buffer(0)
R=[]
for e in A:
    if e['tags'].get('admin_level')=='10':
        g=relpoly(e).buffer(0).intersection(CITY)
        en=e['tags'].get('name:en','').replace(' district','').replace(' District','')
        R.append(dict(n=e['tags']['name'].replace(' район',''),en=en,g=g))
print([(r['n'],r['en'],round(r['g'].area*111*71.6,1)) for r in R], 'city km2',round(CITY.area*111*71.6))
P=json.load(open('/tmp/ky/raw/q2.json'))['elements']
def pt(e): return (e['lon'],e['lat']) if 'lon' in e else (e['center']['lon'],e['center']['lat'])
BAD=re.compile(r'лісництв|ЖК|комплекс|Royal|Водогін|Селище Дніпровської|мікрорайон|\bяр\b|ліс\b|Могила|стежка|городи|Урядовий|Цитадель|Хрещатик|Клінічне',re.I)
seeds=[];seen=set()
def far(p,lim):
    return all(math.hypot((p[0]-q['p'][0])*71.6,(p[1]-q['p'][1])*111.2)>lim for q in seeds)
for kind,lim in (('suburb',0.8),('quarter',1.1),('neighbourhood',1.5)):
    for e in P:
        t=e['tags']
        if t.get('place')!=kind or not t.get('name') or BAD.search(t['name']): continue
        n=re.sub(r'^(село|Село)\s+','',t['name']);p=pt(e)
        if n in seen or not far(p,lim): continue
        if not CITY.contains(Point(p)): continue
        seen.add(n);seeds.append(dict(n=n,en=t.get('name:en') or tr(n),p=p))
print('seeds',len(seeds))
feats=[]
for r in R:
    S=[s for s in seeds if r['g'].contains(Point(s['p']))]
    if not S: S=[dict(n=r['n'],en=r['en'],p=r['g'].representative_point().coords[0])]
    if len(S)==1: cells=[(S[0],r['g'])]
    else:
        V=voronoi_diagram(MultiPoint([s['p'] for s in S]),envelope=r['g'].envelope.buffer(0.2))
        cells=[]
        for s in S:
            c=[v for v in V.geoms if v.contains(Point(s['p']))][0].intersection(r['g'])
            cells.append((s,c))
    for s,c in cells:
        if c.is_empty: continue
        if c.geom_type=='GeometryCollection': c=unary_union([g for g in c.geoms if g.area>0])
        feats.append(dict(n=s['n'],en=s['en'],b=r['n'],ben=r['en'],g=c.simplify(0.0002,preserve_topology=True),pt=[round(s['p'][1],5),round(s['p'][0],5)]))
print('areas',len(feats))
import pickle;pickle.dump(dict(areas=feats,raions=R,city=CITY),open('/tmp/ky/areas.pkl','wb'))
for f in feats[:12]: print(f['n'],f['en'],f['b'],round(f['g'].area*111*71.6,2))
