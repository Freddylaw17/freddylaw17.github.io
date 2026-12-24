# walking network from Overture road segments (no motorways, no rail); vertices joined where coordinates coincide
import duckdb,numpy as np,math,shapely.wkt as WK
R='/tmp/al/raw/';W='/tmp/al/'
S=duckdb.sql(f"select class,g from '{R}ov_seg.parquet' where subtype='road' and class not in ('motorway')").fetchall()
idx={};nodes=[];edges=[]
def nid(x,y):
    k=(round(x,6),round(y,6))
    if k not in idx: idx[k]=len(nodes);nodes.append((y,x))
    return idx[k]
KX=111320*math.cos(math.radians(43.25))
for cl,g in S:
    gg=WK.loads(g);cs=list(gg.coords) if gg.geom_type=='LineString' else [c for p in gg.geoms for c in p.coords]
    for (x1,y1),(x2,y2) in zip(cs,cs[1:]):
        edges.append((nid(x1,y1),nid(x2,y2),math.hypot((y1-y2)*111200,(x1-x2)*KX)))
import os;os.makedirs(W+'net',exist_ok=True)
np.save(W+'net/nodes.npy',np.array(nodes));np.save(W+'net/edges.npy',np.array(edges))
print(len(nodes),len(edges))
