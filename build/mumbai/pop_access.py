# Residents placed on a 0.0015-degree grid (about 160 m) inside each ward, weighted by mapped residential floor area
# (OpenStreetMap buildings) plus slum-cluster land; then 15-minute walk access to churches (2SFCA), 800/1,200/1,600 m.
import json,pickle,numpy as np,sys
from shapely.geometry import shape,Point,box
from shapely.ops import unary_union
from shapely.prepared import prep
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
W='/tmp/mum/work/';R='/tmp/mum/raw/Municipal_Spatial_Data-master/Mumbai/'
A=json.load(open(W+'areas.json'))['features'];o=pickle.load(open(W+'osm.pkl','rb'));G=o['grid']
slum=unary_union([shape(f['geometry']).buffer(0) for f in json.load(open(R+'slumClusters.geojson'))['features']]);ps=prep(slum)
S=0.0015;CELLS=[]
for f in A:
    g=shape(f['geometry']);pg=prep(g);pop=f['properties']['m0']['pop'];x0,y0,x1,y1=g.bounds
    cells=[]
    for i in range(int(y0/S),int(y1/S)+1):
        for j in range(int(x0/S),int(x1/S)+1):
            c=Point((j+.5)*S,(i+.5)*S)
            if not pg.contains(c): continue
            b=box(j*S,i*S,(j+1)*S,(i+1)*S)
            sl=b.intersection(slum).area*110950*105200 if ps.intersects(b) else 0
            cells.append((c.y,c.x,G.get((i,j),0),sl))
    if not cells:
        c=g.representative_point();cells=[(c.y,c.x,1,0)]
    CELLS.append((f['properties']['id'],pop,cells))
# slum floor-area factor K chosen so that the share of residents in slum clusters matches Census 2011 (5,206,473 of 12,442,373 = 41.8%)
def place(K):
    pts=[];ids=[];sl={}
    for sid,pop,cells in CELLS:
        b=np.array([x[2] for x in cells],float);s_=np.array([x[3] for x in cells],float)*K;w=b+s_
        if w.sum()<=0: w=np.ones(len(cells));s_=np.zeros(len(cells))
        f_=pop/w.sum();sl[sid]=100*s_.sum()/w.sum()
        for (la,lo,_,__),v in zip(cells,w*f_):
            if v>0: pts.append((la,lo,v));ids.append(sid)
    tot=sum(sl[s]*p for s,p,_ in CELLS)/sum(p for _,p,_ in CELLS)
    return pts,ids,sl,tot
lo_,hi_=0.01,50.
for _ in range(40):
    K=(lo_*hi_)**.5;_,_,_,t=place(K)
    if t<41.8: lo_=K
    else: hi_=K
pts,ids,SLUMPOP,t=place(K);print('slum factor',round(K,3),'share',round(t,2))
json.dump(dict(K=K,share=SLUMPOP),open(W+'slumpop.json','w'))
P=np.array(pts);PS=np.array(ids);print('pop points',len(P),P[:,2].sum())
nodes,edges=pickle.load(open(W+'walk.pkl','rb'))
nid=np.fromiter(nodes.keys(),dtype=np.int64);ix={k:i for i,k in enumerate(nid)}
N=np.array([nodes[k] for k in nid]);E=np.array([(ix[a],ix[b],d) for a,b,d in edges])
n=len(N);M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
SC=np.array([110950.,105200.]);kt=cKDTree(N*SC)
def snap(la,lo): d,i=kt.query(np.c_[la,lo]*SC);return i,d
pn,pd=snap(P[:,0],P[:,1])
CH=json.load(open(W+'churches.json'));cs=[c for c in CH if c['la'] is not None]
cn,cd=snap(np.array([c['la'] for c in cs]),np.array([c['lo'] for c in cs]))
print('snap median m: pop',np.median(pd),'church',np.median(cd))
uniq=sorted(set(cn.tolist()));Dm=dijkstra(M,indices=uniq,limit=1600);col={u:k for k,u in enumerate(uniq)}
pdc=np.minimum(pd,300)
res={}
for LIM in (800,1200,1600):
    reach=[]
    for j in range(len(cs)):
        d=Dm[col[cn[j]]][pn]+pdc+min(cd[j],300);m=np.where(d<=LIM)[0];reach.append((m,d[m]))
    Rj=np.array([1/max(P[m,2].sum(),1) for m,_ in reach]);Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf)
    for j,(m,d) in enumerate(reach): Ai[m]+=Rj[j];nearest[m]=np.minimum(nearest[m],d)
    out={}
    for s in set(PS):
        mk=PS==s;w=P[mk,2];tot=w.sum();acc=(Ai[mk]*w).sum()/tot
        out[s]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[nearest[mk]>LIM].sum()/tot)
    b=100*P[nearest>LIM,2].sum()/P[:,2].sum();out['_all']=dict(beyond=b,res=float(P[nearest>LIM,2].sum()))
    res[str(LIM)]=out;print(LIM,'beyond %',round(b,1))
json.dump(res,open(W+'access.json','w'))
np.save(W+'pop_pts.npy',P)
