# Walking access: 1,200 m on the OpenStreetMap path network. Residents placed on census 2022 dwelling addresses (CNEFE), weighted to sector populations.
import pickle,math,numpy as np,duckdb,collections,time,json
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
import geopandas as gpd
o=pickle.load(open('work/osm.pkl','rb'));nodes=o['nodes'];edges=o['edges']
ids=np.fromiter(nodes.keys(),dtype=np.int64);idx={k:i for i,k in enumerate(ids)}
xy=np.array([nodes[k] for k in ids]);C=math.cos(math.radians(-23.55))
X=np.c_[xy[:,0]*C*111320,xy[:,1]*110574]
a=np.array([idx[u] for u,v in edges]);b=np.array([idx[v] for u,v in edges])
w=np.hypot(*(X[a]-X[b]).T)
N=len(ids);G=coo_matrix((np.r_[w,w],(np.r_[a,b],np.r_[b,a])),shape=(N,N)).tocsr()
ncomp,lab=connected_components(G,directed=False);big=np.bincount(lab).argmax();ok=lab==big
print('nodes',N,'main component',ok.sum())
T=cKDTree(X[ok]);okidx=np.where(ok)[0]
# residents per node
S=gpd.read_file('raw/SP_setores.gpkg',columns=['CD_SETOR','CD_MUN','v0001'])
S=S[S.CD_MUN=='3550308'];S['v0001']=S['v0001'].fillna(0).astype(float);spop=dict(zip(S.CD_SETOR,S.v0001))
H=duckdb.connect().execute("select COD_SETOR,cast(LATITUDE as double) LATITUDE,cast(LONGITUDE as double) LONGITUDE from 'raw/cnefe_homes.parquet'").fetchnumpy()
H['COD_SETOR']=np.array([x[:15] for x in H['COD_SETOR']]);cnt=collections.Counter(H['COD_SETOR']);wt=np.array([spop.get(s,0)/cnt[s] for s in H['COD_SETOR']])
# sector code formats
print('homes',len(wt),'pop placed',wt.sum(),'sector pop',sum(spop.values()))
miss=S[~S.CD_SETOR.isin(set(cnt))&(S.v0001>0)];rp=miss.geometry.representative_point()
print('sectors without homes',len(miss),miss.v0001.sum())
H['COD_SETOR']=np.r_[H['COD_SETOR'],miss.CD_SETOR.values];H['LONGITUDE']=np.r_[H['LONGITUDE'],rp.x.values];H['LATITUDE']=np.r_[H['LATITUDE'],rp.y.values];wt=np.r_[wt,miss.v0001.values]
HX=np.c_[H['LONGITUDE']*C*111320,H['LATITUDE']*110574]
dd,nn=T.query(HX);node=okidx[nn]
pop=np.bincount(node,weights=wt,minlength=N)
F=pickle.load(open('work/sp_churches.pkl','rb'))
CX=np.array([[c['lo']*C*111320,c['la']*110574] for c in F]);cd,cn=T.query(CX);cnode=okidx[cn]
un,inv=np.unique(cnode,return_inverse=True);mult=np.bincount(inv)
LIMS=[800,1200,1600];t=time.time();catch={L:np.zeros(len(un)) for L in LIMS};reach={L:[] for L in LIMS}
B=6
for s in range(0,len(un),B):
    D=dijkstra(G,indices=un[s:s+B],limit=1600)
    for r in range(D.shape[0]):
        nz=np.where(np.isfinite(D[r]))[0];dv=D[r][nz]
        for L in LIMS:
            q=nz[dv<=L];reach[L].append(q.astype(np.int32));catch[L][s+r]=pop[q].sum()
    if s%1200==0: print(s,len(un),round(time.time()-t),flush=True)
res=dict(node_of_home=node,wt=wt,setor=H['COD_SETOR'],pop=pop,cnode=cnode,dd=dd)
for L in LIMS:
    R=np.where(catch[L]>0,mult/np.maximum(catch[L],1),0);A=np.zeros(N);cov=np.zeros(N,bool)
    for r,nz in enumerate(reach[L]): A[nz]+=R[r];cov[nz]=True
    res['A%d'%L]=A;res['cov%d'%L]=cov;res['catch%d'%L]=catch[L][inv]
    print(L,'beyond share',1-(pop*cov).sum()/pop.sum())
pickle.dump(res,open('work/access.pkl','wb'))
