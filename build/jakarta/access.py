# Dasymetric residents (OSM building floor area on a ~100 m grid, scaled to each kelurahan's 2025 register count)
# and a 15-minute walk (1,200 m on the OSM path network) two-step floating catchment to churches on this map.
# Demand is counted twice: all residents (ppc) and Christian residents (cppc, kelurahan Christian share applied).
import json,numpy as np,sys
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
W='/tmp/jkt/work/'
A=json.load(open(W+'areas.json'))['features']
polys=[shape(f['geometry']).buffer(0) for f in A];tree=STRtree(polys)
G=json.load(open(W+'bgrid.json'))
pts={i:[] for i in range(len(A))}
for la,lo,v in G:
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): pts[int(i)].append((la,lo,v));break
P=[];PS=[];PC=[]
for i,f in enumerate(A):
    m=f['properties']['m'];pop=m['pop'][0] or 0;cs=(m['chr'][0] or 0)/100
    g=pts[i]
    if not g:
        x0,y0,x1,y1=polys[i].bounds
        g=[(y,x,1) for y in np.arange(y0,y1,0.0009) for x in np.arange(x0,x1,0.0009) if polys[i].contains(Point(x,y))] or [(polys[i].representative_point().y,polys[i].representative_point().x,1)]
    sw=sum(v for *_,v in g)
    for la,lo,v in g: P.append((la,lo,pop*v/sw));PS.append(i);PC.append(cs)
P=np.array(P);PS=np.array(PS);PC=np.array(PC)
print('population points',len(P),'sum',int(P[:,2].sum()))
N=np.load(W+'nodes.npy');E=np.load(W+'edges.npy');n=len(N)
M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
SC=np.array([110574.,110400.]);kt=cKDTree(N*SC)
def snap(la,lo): d,i=kt.query(np.c_[la,lo]*SC);return i,d
pn,pd=snap(P[:,0],P[:,1])
CH=json.load(open(W+'churches.json'))
cs=[c for c in CH if c['la'] is not None]
cn,cd=snap(np.array([c['la'] for c in cs]),np.array([c['lo'] for c in cs]))
print('snap median m: pop',round(float(np.median(pd)),1),'church',round(float(np.median(cd)),1))
pdc=np.minimum(pd,300)
out_all={}
for LIM in [int(x) for x in sys.argv[1:]] or [1200,800,1600]:
    uniq=sorted(set(cn.tolist()));col={u:k for k,u in enumerate(uniq)}
    reach=[None]*len(cs)
    byn={}
    for j,u in enumerate(cn): byn.setdefault(int(u),[]).append(j)
    for b in range(0,len(uniq),60):
        sub=uniq[b:b+60]
        D=dijkstra(M,indices=sub,limit=LIM)
        for r,u in enumerate(sub):
            for j in byn[int(u)]:
                d=D[r][pn]+pdc+min(cd[j],300)
                m=np.where(d<=LIM)[0];reach[j]=(m,d[m])
    W1=P[:,2];W2=P[:,2]*PC
    R1=np.array([1/max(W1[m].sum(),1) for m,_ in reach]);R2=np.array([1/max(W2[m].sum(),1) for m,_ in reach])
    A1=np.zeros(len(P));A2=np.zeros(len(P));near=np.full(len(P),np.inf)
    for j,(m,d) in enumerate(reach):
        A1[m]+=R1[j];A2[m]+=R2[j];near[m]=np.minimum(near[m],d)
    out={}
    for i in range(len(A)):
        m=PS==i;w=P[m,2];tot=w.sum()
        if tot<=0: continue
        a1=(A1[m]*w).sum()/tot;a2=(A2[m]*w).sum()/tot
        out[A[i]['properties']['id']]=dict(ppc=(1/a1 if a1>0 else None),cppc=(1/a2 if a2>0 else None),beyond=100*w[near[m]>LIM].sum()/tot)
    tot=P[:,2].sum();b=100*P[near>LIM,2].sum()/tot
    print(LIM,'beyond %',round(b,1),'residents',int(P[near>LIM,2].sum()))
    out['_all']=dict(beyond=b,res=float(P[near>LIM,2].sum()))
    json.dump(out,open(W+('access.json' if LIM==1200 else 'access_%d.json'%LIM),'w'))
