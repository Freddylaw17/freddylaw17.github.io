# walking access: residents (Census 2022 small areas placed on OSM buildings, 50 m squares) to churches over the OSM path network; 2-step floating catchment
import json,numpy as np,pandas as pd,math,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
from pyproj import Transformer
W='/tmp/dub/'
cells=pd.read_pickle(W+'work/cells.pkl');cells=cells[cells.res>0]
lo,la=cells.lo.values,cells.la.values
P=np.c_[la,lo,cells.res.values];PID=cells.ED_GUID.values
N=np.load(W+'net/nodes.npy');E=np.load(W+'net/edges.npy')
KX=math.cos(math.radians(53.35))
def xy(a,b): return np.c_[np.asarray(a)*111200,np.asarray(b)*111320*KX]
n=len(N);M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
NX=xy(N[:,0],N[:,1]);kt=cKDTree(NX)
pd_,pn=kt.query(xy(P[:,0],P[:,1]))
CH=[c for c in json.load(open(W+'work/churches.json'))['cong'] if c['la'] is not None]
cd,cn=kt.query(xy([c['la'] for c in CH],[c['lo'] for c in CH]))
print('snap median m: cells',np.median(pd_),'churches',np.median(cd),flush=True)
LIMS=[800,1200,1600];LMAX=1600
# for each church: nodes within LMAX on the network (local subgraph), then cells snapped to those nodes
pnode_cells={}
order=np.argsort(pn);spn=pn[order];
def cells_of(nodes):
    i=np.searchsorted(spn,nodes,'left');j=np.searchsorted(spn,nodes,'right')
    return i,j
reach=[]
for k,c in enumerate(CH):
    ids=np.array(kt.query_ball_point(NX[cn[k]],LMAX+50))
    sub=M[ids][:,ids]
    src=np.where(ids==cn[k])[0][0]
    d=dijkstra(sub,indices=src,limit=LMAX)
    ok=np.isfinite(d);nodes=ids[ok];dn=d[ok]
    i,j=cells_of(nodes)
    sel=[];dist=[]
    for a,b,dd in zip(i,j,dn):
        if b>a:
            ci=order[a:b];sel.append(ci);dist.append(dd+pd_[ci]+cd[k])
    if sel: sel=np.concatenate(sel);dist=np.concatenate(dist)
    else: sel=np.array([],int);dist=np.array([])
    reach.append((sel,dist))
    if k%500==0: print(k,flush=True)
out={}
ct=cKDTree(xy([c['la'] for c in CH],[c['lo'] for c in CH]))
sl,_=ct.query(xy(P[:,0],P[:,1]))
for L in LIMS:
    Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf)
    Rj=[]
    for sel,dist in reach:
        m=dist<=L;Rj.append(1/max(P[sel[m],2].sum(),1))
    for (sel,dist),r in zip(reach,Rj):
        m=dist<=L;Ai[sel[m]]+=r;np.minimum.at(nearest,sel[m],dist[m])
    far=np.isinf(nearest);nearest[far]=np.maximum(sl[far]*1.3,L+1)
    df=pd.DataFrame({'id':PID,'w':P[:,2],'acc':Ai*P[:,2],'out':P[:,2]*(nearest>L),'walk':np.minimum(nearest,5000)*P[:,2]})
    g=df.groupby('id').sum()
    out[str(L)]={i:dict(ppc=(r.w/r.acc if r.acc>0 else None),beyond=100*r.out/r.w,walk=r.walk/r.w) for i,r in g.iterrows()}
    print('limit',L,'residents beyond %.1f%%'%(100*df.out.sum()/df.w.sum()),flush=True)
    out[str(L)+'_all']=dict(beyond=float(100*df.out.sum()/df.w.sum()),res=float(df.out.sum()))
    if L==1200:
        np.save(W+'work/cell_nearest.npy',np.c_[P,nearest])
json.dump(out,open(W+'work/access.json','w'))
