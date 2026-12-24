# 15-minute walk (1,200 m on OpenStreetMap paths) from mesh-block population points to churches; 2SFCA residents per church.
import json,numpy as np,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
W='/tmp/tor/work/'
P=np.load(W+'pop_pts.npy');PS=np.load(W+'pop_sa2.npy',allow_pickle=True).astype(str)
N=np.load(W+'nodes.npy');E=np.load(W+'edges.npy')
E[:,2]=np.hypot((N[E[:,0].astype(int),0]-N[E[:,1].astype(int),0])*111000,(N[E[:,0].astype(int),1]-N[E[:,1].astype(int),1])*80400)
n=len(N);M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
SC=np.array([111000.,80400.])
kt=cKDTree(N*SC)
def snap(la,lo): d,i=kt.query(np.c_[la,lo]*SC); return i,d
pn,pd_=snap(P[:,0],P[:,1]);pd=pd_
# aggregate building points that snap to the same node within the same neighbourhood
import pandas as PDX
df=PDX.DataFrame(dict(n=pn,s=PS,w=P[:,2],d=pd_,la=P[:,0],lo=P[:,1])).groupby(['n','s']).agg(w=('w','sum'),d=('d','min'),la=('la','first'),lo=('lo','first')).reset_index()
P=np.c_[df.la.values,df.lo.values,df.w.values];PS=df.s.values.astype(str);pn=df.n.values;pd=df.d.values
print('aggregated points',len(P))
CH=json.load(open(W+'churches.json'))['cong']
cs=[c for c in CH if c['la'] is not None]
cn,cd=snap(np.array([c['la'] for c in cs]),np.array([c['lo'] for c in cs]))
print('snap median m: pop',np.median(pd),'church',np.median(cd))
out_all={}
for LIM in [int(x) for x in sys.argv[1:]] or [1200]:
    uniq=sorted(set(cn.tolist()));col={u:k for k,u in enumerate(uniq)}
    reach=[None]*len(cs)
    # building points: allow their snap distance, cap at 300 m
    pdc=np.minimum(pd,300)
    for b in range(0,len(uniq),40):
        sub=uniq[b:b+40]
        D=dijkstra(M,indices=sub,limit=LIM)
        for j in range(len(cs)):
            if cn[j] in sub[:] and b<=col[cn[j]]<b+40:
                d=D[col[cn[j]]-b][pn]+pdc+min(cd[j],300)
                m=np.where(d<=LIM)[0];reach[j]=(m,d[m])
    Rj=np.array([1/max(P[m,2].sum(),1) for m,_ in reach])
    Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf)
    for j,(m,d) in enumerate(reach):
        Ai[m]+=Rj[j];nearest[m]=np.minimum(nearest[m],d)
    out={}
    for s in set(PS):
        m=PS==s;w=P[m,2];tot=w.sum()
        if tot<=0: continue
        acc=(Ai[m]*w).sum()/tot
        out[s]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[nearest[m]>LIM].sum()/tot)
    tot=P[:,2].sum();b=100*P[nearest>LIM,2].sum()/tot
    print(LIM,'beyond %',round(b,1),'residents',int(P[nearest>LIM,2].sum()))
    out['_all']=dict(beyond=b,res=float(P[nearest>LIM,2].sum()))
    json.dump(out,open(W+('access.json' if LIM==1200 else 'access_%d.json'%LIM),'w'))
    if LIM==1200: np.save(W+'nearest.npy',nearest)
