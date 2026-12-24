# residents placed on homes + 2SFCA on the OSM walking network (Singapore method)
import json,numpy as np,collections,sys
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
W='/tmp/seoul/'
AR=json.load(open(W+'areas.json'))
F=json.load(open(W+'raw/dongs_osm.geojson'))['features']
assert all(F[a['i']]['properties']['n']==a['n'] for a in AR)
polys=[shape(f['geometry']) for f in F];tree=STRtree(polys)
def which(x,y):
    p=Point(x,y)
    for i in tree.query(p):
        if polys[i].contains(p): return int(i)
    return None
B=json.load(open(W+'net/bld.json'))
RES={'apartments','residential','house','detached','terrace','semidetached_house','dormitory','bungalow'}
NON={'commercial','retail','industrial','school','university','church','hospital','office','public','warehouse','garage','garages','roof','shed','kindergarten','train_station','government','hotel','civic','parking','construction','service','temple','college','sports_hall','stadium','greenhouse','hut','cabin','transportation','religious','chapel','cathedral','mosque','fire_station','toilets','kiosk','manufacture','farm_auxiliary','supermarket','barn'}
pts=collections.defaultdict(lambda:{'r':[],'y':[]})
for la,lo,a,lv,b,nm in B:
    if a<30 or b in NON: continue
    i=which(lo,la)
    if i is None: continue
    if b in RES: pts[i]['r'].append((la,lo,a*(lv or (12 if b=='apartments' else 3))))
    elif not nm and a<2500: pts[i]['y'].append((la,lo,a*(lv or 3)))
P=[];PS=[];kind=collections.Counter()
for a in AR:
    i=a['i'];pop=a['m']['pop'] or 0
    if not pop: continue
    R,Y=pts[i]['r'],pts[i]['y']
    # apartments + villas on residential tags; the rest on untagged small buildings
    sr=sum(w for *_,w in R)
    if sr>0 and Y:
        share=min(1,(a['m']['apt'] or 0)/100+0.3) if sr>0 else 0
        grp=[(R,pop*share),(Y,pop*(1-share))];kind['both']+=1
    elif R: grp=[(R,pop)];kind['res']+=1
    elif Y: grp=[(Y,pop)];kind['yes']+=1
    else:
        g=polys[i];x0,y0,x1,y1=g.bounds;G=[(y,x,1) for y in np.arange(y0,y1,0.0015) for x in np.arange(x0,x1,0.0019) if g.contains(Point(x,y))] or [(g.representative_point().y,g.representative_point().x,1)]
        grp=[(G,pop)];kind['grid']+=1
    for L,tot in grp:
        sw=sum(w for *_,w in L)
        for la,lo,w in L: P.append((la,lo,tot*w/sw));PS.append(i)
P=np.array(P);PS=np.array(PS);print('points',len(P),'sum',round(P[:,2].sum()),kind)
N=np.load(W+'net_nodes.npy');E=np.load(W+'net_edges.npy');n=len(N)
M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
SC=np.array([110950,88300])
kt=cKDTree(N*SC)
def snap(la,lo):
    d,i=kt.query(np.c_[la,lo]*SC);return i,d
pn,pd=snap(P[:,0],P[:,1])
CH=json.load(open(W+'churches_final.json'))
cs=[c for c in CH if c.get('la') is not None]
cn,cd=snap(np.array([c['la'] for c in cs]),np.array([c['lo'] for c in cs]))
print('snap median m: pop',np.median(pd),'church',np.median(cd))
LIMS=[int(x) for x in sys.argv[1:]] or [1200]
uniq=sorted(set(cn.tolist()));col={u:k for k,u in enumerate(uniq)}
for LIM in LIMS:
    Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf);reach=[]
    for s in range(0,len(uniq),300):
        D=dijkstra(M,indices=uniq[s:s+300],limit=LIM)
        for j in range(len(cs)):
            k=col[cn[j]]
            if not(s<=k<s+300): continue
            d=D[k-s][pn]+pd+cd[j];m=np.where(d<=LIM)[0];reach.append((j,m,d[m]))
    for j,m,d in reach:
        Ai[m]+=1/max(P[m,2].sum(),1);nearest[m]=np.minimum(nearest[m],d)
    ct=cKDTree(np.c_[[c['la'] for c in cs],[c['lo'] for c in cs]]*SC)
    far=np.isinf(nearest);dd,_=ct.query(P[far,:2]*SC);nearest[far]=np.maximum(dd*1.3,LIM+1)
    out={}
    for a in AR:
        m=PS==a['i']
        if not m.any(): continue
        w=P[m,2];tot=w.sum();acc=(Ai[m]*w).sum()/tot
        out[a['i']]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[nearest[m]>LIM].sum()/tot,walk=float((np.minimum(nearest[m],4000)*w).sum()/tot))
    json.dump(out,open(W+'access_%d.json'%LIM,'w'))
    print(LIM,'beyond %',round(100*P[nearest>LIM,2].sum()/P[:,2].sum(),1))
