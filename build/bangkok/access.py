# Residents = WorldPop 2025 100 m cells scaled to the 2025 census total for Bangkok (8,890,112, NSO preliminary);
# 15-minute walk access to churches on this map (2SFCA) on the OpenStreetMap street and path network, 800/1,200/1,600 m.
import json,pickle,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
CENSUS=8890112
P=np.load('work/pop_pts_raw.npy');PS=np.array(json.load(open('work/pop_pts_ids.json')))
K=CENSUS/P[:,2].sum();P[:,2]*=K;print('scale',round(K,4))
nodes,edges=pickle.load(open('work/walk.pkl','rb'))
nid=np.fromiter(nodes.keys(),dtype=np.int64);ix={k:i for i,k in enumerate(nid)}
N=np.array([nodes[k] for k in nid]);E=np.array([(ix[a],ix[b],d) for a,b,d in edges])
n=len(N);M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
SC=np.array([110950.,107900.]);kt=cKDTree(N*SC)
def snap(la,lo): d,i=kt.query(np.c_[la,lo]*SC);return i,d
pn,pd=snap(P[:,0],P[:,1])
cs,_=pickle.load(open('work/classed.pkl','rb'))
cn,cd=snap(np.array([c['la'] for c in cs]),np.array([c['lo'] for c in cs]))
print('snap median m: pop',np.median(pd),'church',np.median(cd))
uniq=sorted(set(cn.tolist()));Dm=dijkstra(M,indices=uniq,limit=1600);col={u:k for k,u in enumerate(uniq)}
pdc=np.minimum(pd,300);res={}
for LIM in (800,1200,1600):
    reach=[]
    for j in range(len(cs)):
        d=Dm[col[cn[j]]][pn]+pdc+min(cd[j],300);m=np.where(d<=LIM)[0];reach.append((m,d[m]))
    Rj=np.array([1/max(P[m,2].sum(),1) for m,_ in reach]);Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf)
    for j,(m,d) in enumerate(reach): Ai[m]+=Rj[j];nearest[m]=np.minimum(nearest[m],d)
    out={}
    for s in set(PS.tolist()):
        mk=PS==s;w=P[mk,2];tot=w.sum();acc=(Ai[mk]*w).sum()/tot
        out[s]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[nearest[mk]>LIM].sum()/tot)
    b=100*P[nearest>LIM,2].sum()/P[:,2].sum();out['_all']=dict(beyond=b,res=float(P[nearest>LIM,2].sum()))
    res[str(LIM)]=out;print(LIM,'beyond %',round(b,1))
json.dump(dict(K=K,acc=res),open('work/access.json','w'))
np.save('work/pop_pts.npy',P)
