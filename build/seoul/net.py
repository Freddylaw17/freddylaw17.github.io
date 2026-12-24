import json,math,numpy as np
d=json.load(open('/tmp/seoul/raw/osm_hw.json'))['elements']
BAD={'motorway','motorway_link','trunk_link','construction','proposed','raceway','bus_guideway','busway','elevator','platform','rest_area','services'}
ids={};edges=[]
def nid(la,lo):
    k=(round(la,7),round(lo,7))
    if k not in ids: ids[k]=len(ids)
    return ids[k]
for w in d:
    t=w['tags'];hw=t.get('highway')
    if hw in BAD or t.get('foot')=='no' or t.get('access') in ('private','no') or t.get('area')=='yes': continue
    if hw=='trunk' and t.get('sidewalk') in (None,'no','none') and t.get('foot')!='yes': continue  # urban expressways
    g=w['geometry']
    for a,b in zip(g,g[1:]):
        if a is None or b is None: continue
        i=nid(a['lat'],a['lon']);j=nid(b['lat'],b['lon'])
        edges.append((i,j,math.hypot((a['lat']-b['lat'])*110950,(a['lon']-b['lon'])*88300)))
N=np.zeros((len(ids),2))
for (la,lo),i in ids.items(): N[i]=(la,lo)
np.save('/tmp/seoul/net_nodes.npy',N);np.save('/tmp/seoul/net_edges.npy',np.array(edges))
print(len(ids),len(edges))
