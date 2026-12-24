# compact building list from the Overpass dump: lat, lon, footprint m2, levels, type
import json,math
d=json.load(open('/tmp/seoul/raw/osm_bld.json'))['elements']
out=[]
for w in d:
    g=w.get('geometry');t=w.get('tags',{})
    if not g or len(g)<3: continue
    xs=[p['lon'] for p in g if p];ys=[p['lat'] for p in g if p]
    a=0
    for k in range(len(xs)-1): a+=xs[k]*ys[k+1]-xs[k+1]*ys[k]
    a=abs(a)/2*110950*88300
    lv=t.get('building:levels')
    try: lv=float(lv)
    except: lv=None
    out.append((round(sum(ys)/len(ys),6),round(sum(xs)/len(xs),6),round(a),lv,t.get('building'),1 if t.get('name') else 0))
json.dump(out,open('/tmp/seoul/net/bld.json','w'))
import collections;print(len(out),collections.Counter(o[4] for o in out).most_common(15))
