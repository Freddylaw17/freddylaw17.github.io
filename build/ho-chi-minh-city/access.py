# Residents: WorldPop 2020 constrained 100 m grid scaled to each barangay's 2020 Census total. 15-minute walk (2SFCA) at
# 800/1,200/1,600 m on the OSM street and path network, to the churches on this map.
import json,pickle,numpy as np,rasterio,shapely
from rasterio.windows import from_bounds
from shapely.geometry import shape
from shapely.strtree import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
W='/tmp/hcm/work/'
A=json.load(open(W+'areas.json'))['features'];polys=[shape(f['geometry']) for f in A];tree=STRtree(polys)
with rasterio.open('/tmp/hcm/raw/wp2025.tif') as r:
    win=from_bounds(106.0,8.5,107.65,11.55,r.transform);a=r.read(1,window=win).astype(float);T=r.window_transform(win)
a[~np.isfinite(a)]=0;a[a<0]=0
rows,cols=np.nonzero(a>0);v=a[rows,cols];xs=T.c+(cols+.5)*T.a;ys=T.f+(rows+.5)*T.e
pi,gi=tree.query(shapely.points(xs,ys),predicate='within')
sid=np.full(len(xs),-1);sid[pi]=gi
pts=[];ids=[]
for i,f in enumerate(A):
    mk=sid==i;pop=f['properties']['pop']
    if v[mk].sum()<=0 or pop<=0:
        c=polys[i].representative_point();pts.append((c.y,c.x,pop));ids.append(i);continue
    sc=pop/v[mk].sum()
    for y,x,ww in zip(ys[mk],xs[mk],v[mk]): pts.append((y,x,ww*sc));ids.append(i)
P=np.array(pts);PS=np.array(ids);print('pop points',len(P),round(P[:,2].sum()))
nodes,edges=pickle.load(open(W+'walk.pkl','rb'))
nid=np.fromiter(nodes.keys(),dtype=np.int64);ix={k:i for i,k in enumerate(nid)}
N=np.array([nodes[k] for k in nid]);E=np.array([(ix[a],ix[b],d) for a,b,d in edges])
n=len(N);M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
SC=np.array([110950.,109300.]);kt=cKDTree(N*SC)
def snap(la,lo): d,i=kt.query(np.c_[la,lo]*SC);return i,d
pn,pd=snap(P[:,0],P[:,1]);pdc=np.minimum(pd,300)
CH=json.load(open(W+'churches.json'))['ch']
cn,cd=snap(np.array([c['la'] for c in CH]),np.array([c['lo'] for c in CH]))
print('snap median m: pop',np.median(pd),'church',np.median(cd))
# node -> list of pop points
order=np.argsort(pn);pn_s=pn[order];starts=np.searchsorted(pn_s,np.arange(n));ends=np.searchsorted(pn_s,np.arange(n),side='right')
uniq=np.unique(cn);reach_u={}
for k in range(0,len(uniq),40):
    ch=uniq[k:k+40];Dm=dijkstra(M,indices=ch,limit=1600-0.0)
    for r_,u in enumerate(ch):
        row=Dm[r_];nd=np.where(np.isfinite(row))[0]
        pp=[order[starts[q]:ends[q]] for q in nd if ends[q]>starts[q]]
        dd=[np.full(ends[q]-starts[q],row[q]) for q in nd if ends[q]>starts[q]]
        reach_u[u]=(np.concatenate(pp),np.concatenate(dd)) if pp else (np.array([],int),np.array([]))
    del Dm
res={}
for LIM in (800,1200,1600):
    reach=[]
    for j in range(len(CH)):
        pp,dd=reach_u[cn[j]];d=dd+pdc[pp]+min(cd[j],300);mm=d<=LIM;reach.append((pp[mm],d[mm]))
    Rj=np.array([1/max(P[mm,2].sum(),1) for mm,_ in reach]);Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf)
    for j,(mm,d) in enumerate(reach):
        np.add.at(Ai,mm,Rj[j]);np.minimum.at(nearest,mm,d)
    out={}
    for i,f in enumerate(A):
        mk=PS==i;ww=P[mk,2];tot=ww.sum();acc=(Ai[mk]*ww).sum()/tot if tot>0 else 0
        out[f['properties']['id']]=dict(ppc=(1/acc if acc>0 else None),beyond=(100*ww[nearest[mk]>LIM].sum()/tot if tot>0 else None))
    out['_all']=dict(beyond=100*P[nearest>LIM,2].sum()/P[:,2].sum(),res=float(P[nearest>LIM,2].sum()))
    res[str(LIM)]=out;print(LIM,'beyond %',round(out['_all']['beyond'],1))
json.dump(res,open(W+'access.json','w'));np.save(W+'pop_pts.npy',P)
