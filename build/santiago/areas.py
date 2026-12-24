# Census zones of INE's Gran Santiago urban area (Census 2024), names from OpenStreetMap places, blocks for walking access.
import json,glob,pickle,collections,re,sys
sys.path.insert(0,'/tmp/sc/build')
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
R='/tmp/sc/raw/';W='/tmp/sc/work/'
Z=json.load(open(R+'zones.geojson'))['features']
areas=[]
for f in Z:
    p=f['properties']; g=shape(f['geometry']).buffer(0)
    areas.append(dict(id=str(p['ID_ZONA']),code=p['COD_ZONA'],dist=p['NOM_DISTRITO'],com=p['NOM_COMUNA'],c=p,geom=g))
T=STRtree([a['geom'] for a in areas]); idx={a['id']:i for i,a in enumerate(areas)}
blocks=[]
for fn in glob.glob(R+'mz/mz_*.json'):
    for f in json.load(open(fn))['features']:
        a=f['attributes']; n=a['n_per'] or 0
        if n<=0 or not f.get('geometry'): continue
        rings=f['geometry']['rings']; xs=[x for r in rings for x,y in r]; ys=[y for r in rings for x,y in r]
        i=idx.get(str(a['ID_ZONA']))
        if i is None: continue
        blocks.append((sum(ys)/len(ys),sum(xs)/len(xs),n,i))
print('blocks',len(blocks),sum(b[2] for b in blocks))
# names: OSM place nodes inside the zone (suburb > quarter > neighbourhood), else the census district name
O=pickle.load(open(W+'osm.pkl','rb'))
RK={'suburb':0,'quarter':1,'neighbourhood':2,'village':3,'town':4}
inside=collections.defaultdict(list)
for la,lo,t in O['place']:
    if t.get('place') not in RK: continue
    h=T.query(Point(lo,la),predicate='within')
    for i in h: inside[int(i)].append((RK[t['place']],t['name']))
for i,a in enumerate(areas):
    c=sorted(inside[i])
    nm=[n for r,n in c if n.lower()!=a['com'].lower()]
    if not nm:
        rp=a['geom'].representative_point(); best=None
        for la,lo,t in O['place']:
            if t.get('place') not in RK or t['name'].lower()==a['com'].lower(): continue
            d=((la-rp.y)*110570)**2+((lo-rp.x)*92700)**2
            if d<800**2 and (best is None or d<best[0]): best=(d,t['name'])
        if best: nm=['near '+best[1]]
    a['n']=' / '.join(dict.fromkeys(nm[:2])) if nm else a['dist']
    a['n0']=bool(nm)
dup=collections.Counter((a['com'],a['n']) for a in areas)
for a in areas:
    if dup[(a['com'],a['n'])]>1: a['n']=a['n']+' (zone '+str(a['code'])+')'
print('named from OSM',sum(a['n0'] for a in areas),'of',len(areas))
print([ (a['com'],a['n']) for a in areas[:30]])
pickle.dump(dict(areas=areas,blocks=blocks),open(W+'areas.pkl','wb'))
