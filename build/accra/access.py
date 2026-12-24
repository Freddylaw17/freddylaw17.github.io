# Walking access: two-step floating catchment on the OpenStreetMap path network (800/1,200/1,600 m), residents on the WorldPop 100 m grid
import json,numpy as np,math
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
A=json.load(open('/tmp/acc/areas.json'))
P0=json.load(open('/tmp/acc/respts.json'))
P=np.array([(p[0],p[1],p[2]) for p in P0]);PS=np.array([p[3] for p in P0])
K=math.cos(math.radians(5.6))
N=np.load('/tmp/acc/net/nodes.npy');E=np.load('/tmp/acc/net/edges.npy')
key=np.minimum(E[:,0],E[:,1]).astype(np.int64)*10_000_000+np.maximum(E[:,0],E[:,1]).astype(np.int64)
_,ui=np.unique(key,return_index=True);E=E[ui];print('edges dedup',len(E))
n=len(N);M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
kt=cKDTree(np.c_[N[:,0]*111132,N[:,1]*111320*K])
def snap(la,lo):
    d,i=kt.query(np.c_[la*111132,lo*111320*K]);return i,d
pn,pd=snap(P[:,0],P[:,1])
C=[c for c in json.load(open('/tmp/acc/churches0.json')) if c.get('la') is not None]
cn,cd=snap(np.array([c['la'] for c in C]),np.array([c['lo'] for c in C]))
print('points',len(P),'churches',len(C),'snap median',np.median(pd),np.median(cd))
# node -> list of resident points snapped to it
order=np.argsort(pn);pn_s=pn[order]
uniq=sorted(set(cn.tolist()));col={u:k for k,u in enumerate(uniq)}
reach_node={}
B=40
for s in range(0,len(uniq),B):
    idx=uniq[s:s+B];D=dijkstra(M,indices=idx,limit=1600)
    for r,u in enumerate(idx):
        row=D[r];hit=np.where(np.isfinite(row))[0]
        reach_node[u]=(hit,row[hit])
    if s%400==0: print('dijkstra',s,len(uniq),flush=True)
# map reached nodes to resident points
start=np.searchsorted(pn_s,np.arange(n));end=np.searchsorted(pn_s,np.arange(n),side='right')
reach=[]
for j in range(len(C)):
    hit,dist=reach_node[cn[j]]
    cnt=end[hit]-start[hit];m=cnt>0;hit=hit[m];dist=dist[m];cnt=cnt[m]
    pts=np.concatenate([order[start[h]:end[h]] for h in hit]) if len(hit) else np.array([],int)
    dd=np.repeat(dist,cnt)+pd[pts]+cd[j] if len(hit) else np.array([])
    reach.append((pts,dd))
out={}
for LIM in (800,1200,1600):
    R=[(m[d<=LIM],d[d<=LIM]) for m,d in reach]
    Rj=np.array([1/max(P[m,2].sum(),1) for m,_ in R])
    Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf)
    for j,(m,d) in enumerate(R):
        Ai[m]+=Rj[j];np.minimum.at(nearest,m,d)
    res={}
    for a in A:
        sid=a['id'];mm=PS==sid;w=P[mm,2];tot=w.sum()
        if tot<=0: res[sid]=dict(ppc=None,beyond=None);continue
        acc=(Ai[mm]*w).sum()/tot
        res[sid]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[nearest[mm]>LIM].sum()/tot)
    out[str(LIM)]=res
    print(LIM,'beyond %',round(100*P[nearest>LIM,2].sum()/P[:,2].sum(),1))
json.dump(out,open('/tmp/acc/access.json','w'))
