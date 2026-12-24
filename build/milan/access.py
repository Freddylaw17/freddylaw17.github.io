import json,pickle,numpy as np,collections,math
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
A={a['id']:a for a in json.load(open('/tmp/mil/areas.json'))}
g24=pickle.load(open('/tmp/mil/grid.pkl','rb'))
# scale grid (rounded, suppressed) to CBS district totals
s=collections.Counter()
for la,lo,v,i in g24: s[i]+=v
P=np.array([(la,lo,(v*A[i]['pop']/s[i] if s[i] else 0)) for la,lo,v,i in g24]);PS=np.array([i for *_,i in g24])
K=math.cos(math.radians(45.47))
N=np.load('/tmp/mil/net/nodes.npy');E=np.load('/tmp/mil/net/edges.npy')
n=len(N);M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
kt=cKDTree(np.c_[N[:,0]*111132,N[:,1]*111320*K])
def snap(la,lo):
    d,i=kt.query(np.c_[la*111132,lo*111320*K]);return i,d
pn,pd=snap(P[:,0],P[:,1])
C=[c for c in json.load(open('/tmp/mil/churches0.json')) if c.get('la') is not None]
# one point per location (congregations sharing a building count separately as churches)
cn,cd=snap(np.array([c['la'] for c in C]),np.array([c['lo'] for c in C]))
print('snap median',np.median(pd),np.median(cd))
out={}
for LIM in (800,1200,1600):
    uniq=sorted(set(cn.tolist()));D=dijkstra(M,indices=uniq,limit=LIM);col={u:k for k,u in enumerate(uniq)}
    reach=[]
    for j in range(len(C)):
        d=D[col[cn[j]]][pn]+pd+cd[j];m=np.where(d<=LIM)[0];reach.append((m,d[m]))
    Rj=np.array([1/max(P[m,2].sum(),1) for m,_ in reach])
    Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf)
    for j,(m,d) in enumerate(reach): Ai[m]+=Rj[j];nearest[m]=np.minimum(nearest[m],d)
    res={}
    for sid in A:
        m=PS==sid;w=P[m,2];tot=w.sum()
        if tot<=0: res[sid]=dict(ppc=None,beyond=None);continue
        acc=(Ai[m]*w).sum()/tot
        res[sid]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[nearest[m]>LIM].sum()/tot)
    out[LIM]=res
    print(LIM,'beyond %',round(100*P[nearest>LIM,2].sum()/P[:,2].sum(),1))
json.dump(out,open('/tmp/mil/access.json','w'))
