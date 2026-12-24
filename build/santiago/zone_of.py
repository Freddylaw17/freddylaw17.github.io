import json,pickle
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
Z=json.load(open('/tmp/sc/raw/zones.geojson'))['features']
G=[shape(f['geometry']).buffer(0) for f in Z]; T=STRtree(G)
def zone(la,lo):
    p=Point(lo,la); h=T.query(p,predicate='within')
    if len(h): return int(h[0])
    return int(T.nearest(p))
def comuna(i): return Z[i]['properties']['NOM_COMUNA']
