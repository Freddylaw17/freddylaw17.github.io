# Dasymetric population (OSM residential buildings x levels within each unit) + 15-minute walk (1,200 m on OSM paths) 2SFCA
import json,pickle,numpy as np,collections,math,sys
from shapely.geometry import Point
from shapely.strtree import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
U=pickle.load(open('/tmp/gva/units.pkl','rb')); A={a['id']:a for a in json.load(open('/tmp/gva/areas.json'))}
G=[u['geom'] for u in U]; ids=[u['id'] for u in U]; TR=STRtree(G)
K=math.cos(math.radians(46.2))
bld=json.load(open('/tmp/gva/raw/bld.json'))
LV={'apartments':5,'residential':4,'dormitory':4,'house':2,'detached':2,'semidetached_house':2,'terrace':2,'bungalow':1,'farm':2,'yes':2}
WT={'yes':0.6}
pts=collections.defaultdict(list)
xy=np.array([(b[1],b[0]) for b in bld])
from shapely import points as spoints
P0=spoints(xy)
qi,gi=TR.query(P0,predicate='within')
for q,g in zip(qi,gi):
    la,lo,ar,lv,b=bld[q]
    pts[ids[g]].append((la,lo,ar*(lv or LV.get(b,2))*WT.get(b,1.0)))
P=[];PS=[];grid=0
for i,u in enumerate(U):
    a=A[u['id']]; tot=a['pop'] or 0
    L=pts.get(u['id'],[])
    if not L:
        c=u['geom'].representative_point(); L=[(c.y,c.x,1)]; grid+=1
    sw=sum(w for *_,w in L)
    for la,lo,w in L: P.append((la,lo,tot*w/sw)); PS.append(u['id'])
P=np.array(P); PS=np.array(PS); print('pop points',len(P),'sum',round(P[:,2].sum()),'units without buildings',grid)
N=np.load('/tmp/gva/raw/nodes.npy'); E=np.load('/tmp/gva/raw/edges.npy')
n=len(N); M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
kt=cKDTree(np.c_[N[:,0]*111132,N[:,1]*111320*K])
def snap(la,lo):
    d,i=kt.query(np.c_[la*111132,lo*111320*K]); return i,d
pn,pd=snap(P[:,0],P[:,1])
C=pickle.load(open('/tmp/gva/churches.pkl','rb'))
cs=[c for c in C if c.get('p')!='area']
cn,cd=snap(np.array([c['la'] for c in cs]),np.array([c['lo'] for c in cs]))
print('snap median m: pop',np.median(pd),'church',np.median(cd))
out={}
for LIM in (800,1200,1600):
    uniq=sorted(set(cn.tolist()))
    D=dijkstra(M,indices=uniq,limit=LIM)
    col={u:k for k,u in enumerate(uniq)}
    reach=[]
    for j,c in enumerate(cs):
        d=D[col[cn[j]]][pn]+pd+cd[j]
        m=np.where(d<=LIM)[0]; reach.append((m,d[m]))
    Rj=np.array([1/max(P[m,2].sum(),1) for m,_ in reach])
    Ai=np.zeros(len(P)); nearest=np.full(len(P),np.inf)
    for j,(m,d) in enumerate(reach):
        Ai[m]+=Rj[j]; nearest[m]=np.minimum(nearest[m],d)
    res={}
    for s in set(PS):
        m=PS==s; w=P[m,2]; tot=w.sum()
        if tot<=0: res[s]=dict(ppc=None,beyond=None); continue
        acc=(Ai[m]*w).sum()/tot
        res[s]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[nearest[m]>LIM].sum()/tot)
    out[LIM]=res
    tot=P[:,2].sum(); fr=np.char.startswith(PS.astype(str),'FR'); far=nearest>LIM
    print(LIM,'beyond walk %',round(100*P[far,2].sum()/tot,1),'CH',round(100*P[far&~fr,2].sum()/P[~fr,2].sum(),1),'FR',round(100*P[far&fr,2].sum()/P[fr,2].sum(),1))
json.dump(out,open('/tmp/gva/access.json','w'))
