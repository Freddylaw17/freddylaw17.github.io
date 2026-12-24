# walking network from Overture Maps road segments (OpenStreetMap-based): motorways left out (trunk roads kept: in villages they are the main street)
import duckdb,numpy as np,math,re,os
from shapely import wkt
D=duckdb.connect().execute("select class,g from '/tmp/bu/raw/ov_seg.parquet' union all select class,g from '/tmp/bu/raw/ov_trunk.parquet'").fetchall()
idx={};coords=[];E=[]
def nid(lo,la):
    k=(round(lo,6),round(la,6))
    if k not in idx: idx[k]=len(coords);coords.append((la,lo))
    return idx[k]
for cl,g in D:
    pts=wkt.loads(g).coords
    prev=None
    for lo,la in pts:
        i=nid(lo,la)
        if prev is not None and prev!=i:
            a,b=coords[prev],coords[i]
            E.append((prev,i,math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*math.cos(math.radians(a[0])))))
        prev=i
os.makedirs('/tmp/bu/net',exist_ok=True)
np.save('/tmp/bu/net/nodes.npy',np.array(coords));np.save('/tmp/bu/net/edges.npy',np.array(E))
print('nodes',len(coords),'edges',len(E))
