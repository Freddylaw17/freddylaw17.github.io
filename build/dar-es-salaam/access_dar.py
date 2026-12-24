import json,numpy as np,collections,math
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from shapely import wkt
from shapely.strtree import STRtree
from shapely.geometry import Point
A=json.load(open('/tmp/dar/areas.json'));G=[wkt.loads(a['geom']) for a in A];TR=STRtree(G)
P0=json.load(open('/tmp/dar/respts.json'))
P=np.array([(p[0],p[1],p[2]) for p in P0]);PS=np.array([p[3] for p in P0])
K=math.cos(math.radians(6.8))
N=np.load('/tmp/dar/net/nodes.npy');E=np.load('/tmp/dar/net/edges.npy')
key=np.minimum(E[:,0],E[:,1]).astype(np.int64)*10_000_000+np.maximum(E[:,0],E[:,1]).astype(np.int64)
_,ui=np.unique(key,return_index=True);E=E[ui];print('edges dedup',len(E))
n=len(N);M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
kt=cKDTree(np.c_[N[:,0]*111132,N[:,1]*111320*K])
def snap(la,lo):
    d,i=kt.query(np.c_[la*111132,lo*111320*K]);return i,d
pn,pd=snap(P[:,0],P[:,1])
C=[c for c in json.load(open('/tmp/dar/churches0.json')) if c.get('la') is not None]
cn,cd=snap(np.array([c['la'] for c in C]),np.array([c['lo'] for c in C]))
print('snap median',np.median(pd),np.median(cd))
out={}
uniq=sorted(set(cn.tolist()));col={u:k for k,u in enumerate(uniq)}
REACH={800:[None]*len(C),1200:[None]*len(C),1600:[None]*len(C)}
byu=collections.defaultdict(list)
for j in range(len(C)): byu[cn[j]].append(j)
for s0 in range(0,len(uniq),60):
    ch=uniq[s0:s0+60];Dc=dijkstra(M,indices=ch,limit=1600)
    for r,u in enumerate(ch):
        for j in byu[u]:
            d=Dc[r][pn]+pd+cd[j]
            for L in REACH: m=np.where(d<=L)[0];REACH[L][j]=(m,d[m])
    del Dc
for LIM in (800,1200,1600):
    reach=REACH[LIM]
    Rj=np.array([1/max(P[m,2].sum(),1) for m,_ in reach])
    Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf)
    for j,(m,d) in enumerate(reach): Ai[m]+=Rj[j];nearest[m]=np.minimum(nearest[m],d)
    res={}
    for a in A:
        sid=a['id'];m=PS==sid;w=P[m,2];tot=w.sum()
        if tot<=0: res[sid]=dict(ppc=None,beyond=None);continue
        acc=(Ai[m]*w).sum()/tot
        res[sid]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[nearest[m]>LIM].sum()/tot)
    out[str(LIM)]=res
    print(LIM,'beyond %',round(100*P[nearest>LIM,2].sum()/P[:,2].sum(),1))
json.dump(out,open('/tmp/dar/access.json','w'))
