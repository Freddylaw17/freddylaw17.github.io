# Residents placed on a 75 m grid inside each village's residential land (OpenStreetMap landuse=residential; whole village if none),
# then two-step floating catchment by straight-line distance: 900 m ~ a 15-minute walk (1,200 m along streets, detour factor 1.33).
import json,math,collections,numpy as np
from shapely import wkt
from shapely.geometry import shape,Polygon,MultiPolygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
import shapely
A=json.load(open('/tmp/tp/areas.json'))
R=json.load(open('/tmp/tp/raw/osm_res.json'))['elements']
polys=[]
for e in R:
    try:
        if e['type']=='way':
            cs=[(p['lon'],p['lat']) for p in e['geometry']]
            if len(cs)>=4: polys.append(Polygon(cs).buffer(0))
        else:
            for m in e.get('members',[]):
                if m.get('role')=='outer' and m.get('geometry') and len(m['geometry'])>=4: polys.append(Polygon([(p['lon'],p['lat']) for p in m['geometry']]).buffer(0))
    except Exception: pass
RES=STRtree(polys);print('res polys',len(polys))
K=math.cos(math.radians(25.05));step=75/111000
pts=[];own=[]
nres=0
for a in A:
    g=wkt.loads(a['geom'])
    cand=[polys[i] for i in RES.query(g)]
    r=unary_union(cand).intersection(g) if cand else None
    use=r if (r is not None and not r.is_empty and r.area>0.03*g.area or (r is not None and not r.is_empty and r.area>2e-6)) else g
    if use is not g: nres+=1
    x0,y0,x1,y1=use.bounds
    xs=np.arange(x0+step/2/K,x1,step/K);ys=np.arange(y0+step/2,y1,step)
    gp=[(y,x) for y in ys for x in xs]
    if gp:
        inside=shapely.contains_xy(use,np.array([p[1] for p in gp]),np.array([p[0] for p in gp]))
        gp=[p for p,k in zip(gp,inside) if k]
    if not gp: c=use.representative_point();gp=[(c.y,c.x)]
    w=a['pop']/len(gp)
    for la,lo in gp: pts.append((la,lo,w));own.append(a['id'])
print('villages using residential land',nres,'of',len(A),'points',len(pts))
P=np.array(pts);own=np.array(own)
C=[c for c in json.load(open('/tmp/tp/churches0.json')) if c.get('la') is not None]
XY=lambda la,lo:np.c_[np.asarray(la)*111132,np.asarray(lo)*111320*K]
pk=cKDTree(XY(P[:,0],P[:,1]));ck=XY([c['la'] for c in C],[c['lo'] for c in C])
dn,_=cKDTree(ck).query(XY(P[:,0],P[:,1]))
out={}
for walk,r in ((800,600),(1200,900),(1600,1200)):
    reach=pk.query_ball_point(ck,r)
    Rj=np.array([1/max(P[m,2].sum(),1) for m in reach])
    Ai=np.zeros(len(P))
    for j,m in enumerate(reach): Ai[m]+=Rj[j]
    res={}
    idx=collections.defaultdict(list)
    for i,o in enumerate(own): idx[o].append(i)
    for a in A:
        m=np.array(idx[a['id']]);w=P[m,2];tot=w.sum()
        if tot<=0: res[a['id']]=dict(ppc=None,beyond=None);continue
        acc=(Ai[m]*w).sum()/tot
        res[a['id']]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[dn[m]>r].sum()/tot)
    out[walk]=res
    print(walk,'beyond %',round(100*P[dn>r,2].sum()/P[:,2].sum(),1))
json.dump(out,open('/tmp/tp/access.json','w'))
