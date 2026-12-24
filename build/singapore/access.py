# dasymetric population points + 15-minute walk (1,200 m on OSM paths) 2SFCA
import json,numpy as np,collections,math
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
W='/tmp/sg/'
A={a['id']:a for a in json.load(open(W+'areas.json'))}
sz=json.load(open(W+'raw/sz_bnd.geojson'))['features']
polys=[shape(f['geometry']) for f in sz]; szid=[f['properties']['SUBZONE_C'] for f in sz]
tree=STRtree(polys)
def which(x,y):
    p=Point(x,y)
    for i in tree.query(p):
        if polys[i].contains(p): return szid[i]
    return None
# HDB blocks
hd=json.load(open(W+'raw/hdb_exist.geojson'))['features']
hpts=[]
for f in hd:
    g=shape(f['geometry']); c=g.representative_point()
    hpts.append((c.y,c.x,g.area*1.2e10))
ht=cKDTree(np.array([(p[0],p[1]) for p in hpts]))
res=json.load(open(W+'net/res_bld.json'))
opts=[]
for la,lo,ar,lv,b,nm in res:
    if ht.query((la,lo))[0]<0.00025: continue   # same as an HDB block
    if b=='dormitory': continue                  # worker dormitories are outside the resident count
    lv=lv or (10 if b in('apartments','residential','condominium') else 2.5)
    opts.append((la,lo,ar*lv))
pts=collections.defaultdict(lambda:{'h':[],'o':[]})
for la,lo,w in hpts:
    s=which(lo,la); 
    if s: pts[s]['h'].append((la,lo,w))
for la,lo,w in opts:
    s=which(lo,la)
    if s: pts[s]['o'].append((la,lo,w))
P=[];PS=[]
nogrid=0
for i,s in enumerate(szid):
    a=A.get(s); 
    if not a or not a['pop']: continue
    ph=a['pop']*(a['hdb'] or 0)/100; po=a['pop']-ph
    H,O=pts[s]['h'],pts[s]['o']
    if not H: po+=ph; ph=0
    if not O: ph+=po; po=0
    if not H and not O:
        g=polys[i]; x0,y0,x1,y1=g.bounds; G=[]
        for y in np.arange(y0,y1,0.0018):
            for x in np.arange(x0,x1,0.0018):
                if g.contains(Point(x,y)): G.append((y,x,1))
        if not G: c=g.representative_point(); G=[(c.y,c.x,1)]
        O=G; po=a['pop']; nogrid+=1
    for grp,tot in ((H,ph),(O,po)):
        sw=sum(w for *_,w in grp)
        for la,lo,w in grp:
            if tot>0: P.append((la,lo,tot*w/sw)); PS.append(s)
P=np.array(P); print('pop points',len(P),'sum',P[:,2].sum(),'grid subzones',nogrid)
# network
N=np.load(W+'net/nodes.npy'); E=np.load(W+'net/edges.npy')
n=len(N); M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
kt=cKDTree(N*[1,0.99972])
def snap(la,lo):
    d,i=kt.query(np.c_[la,lo*0.99972]); return i,d*110574
pn,pd=snap(P[:,0],P[:,1])
CH=json.load(open(W+'churches_final.json'))
cs=[c for c in CH['cong'] if c['la'] is not None]
cn,cd=snap(np.array([c['la'] for c in cs]),np.array([c['lo'] for c in cs]))
print('snap median m: pop',np.median(pd),'church',np.median(cd))
import sys
LIM=int(sys.argv[1]) if len(sys.argv)>1 else 1200
uniq=sorted(set(cn.tolist()))
D=dijkstra(M,indices=uniq,limit=LIM)
col={u:k for k,u in enumerate(uniq)}
# distance church->point = network + both snap distances
reach=[]  # per church: (point idx array, dist)
for j,c in enumerate(cs):
    d=D[col[cn[j]]][pn]+pd+cd[j]
    m=np.where(d<=LIM)[0]; reach.append((m,d[m]))
Rj=np.array([1/ max(P[m,2].sum(),1) for m,_ in reach])
Ai=np.zeros(len(P)); nearest=np.full(len(P),np.inf)
for j,(m,d) in enumerate(reach):
    Ai[m]+=Rj[j]; nearest[m]=np.minimum(nearest[m],d)
# nearest church distance beyond 1200: straight line estimate * 1.3
ct=cKDTree(np.c_[[c['la'] for c in cs],np.array([c['lo'] for c in cs])*0.99972])
far=np.isinf(nearest); dd,_=ct.query(np.c_[P[far,0],P[far,1]*0.99972]); nearest[far]=np.maximum(dd*110574*1.3,LIM+1)
out={}
PS=np.array(PS)
for s in set(PS):
    m=PS==s; w=P[m,2]; tot=w.sum()
    acc=(Ai[m]*w).sum()/tot
    out[s]=dict(ppc=(1/acc if acc>0 else None),beyond=100*w[nearest[m]>LIM].sum()/tot,walk=float((np.minimum(nearest[m],4000)*w).sum()/tot))
json.dump(out,open(W+('access.json' if LIM==1200 else 'access_%d.json'%LIM),'w'))
# overall
tot=P[:,2].sum(); print('beyond 15 min walk %',100*P[nearest>LIM,2].sum()/tot)
# straight-line variant for sensitivity (1 km)
json.dump({'n_points':len(P)},open(W+'net/meta.json','w'))
