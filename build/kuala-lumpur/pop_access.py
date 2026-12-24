# Residents from WorldPop 2020 constrained 100 m grid, summed to a 0.002-degree grid (about 220 m) and scaled to each
# constituency's Census 2020 total; then 15-minute walk access to churches (2SFCA) at 800/1,200/1,600 m on the OSM path
# network, for all residents and for estimated Christians (constituency share, spread evenly).
import json,pickle,numpy as np,rasterio
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
W='/tmp/kl/work/'
A=json.load(open(W+'areas.json'))['features'];polys=[shape(f['geometry']) for f in A];tree=STRtree(polys)
with rasterio.open('/tmp/kl/raw/wp2020.tif') as r:
    a=r.read(1).astype(float);a[a<0]=0;a[np.isnan(a)]=0;T=r.transform
rows,cols=np.nonzero(a>0);v=a[rows,cols];xs=T.c+(cols+.5)*T.a;ys=T.f+(rows+.5)*T.e
m=(xs>101.2)&(xs<101.95)&(ys>2.6)&(ys<3.45);xs,ys,v=xs[m],ys[m],v[m]
S=0.002;gi=np.floor(ys/S).astype(int);gj=np.floor(xs/S).astype(int)
key=gi*100000+gj;u,inv=np.unique(key,return_inverse=True);w=np.bincount(inv,v)
cy=(u//100000+.5)*S;cx=(u%100000+.5)*S
sid=np.full(len(u),-1)
for k,(y,x) in enumerate(zip(cy,cx)):
    p=Point(x,y)
    for i in tree.query(p):
        if polys[i].contains(p): sid[k]=i;break
pts=[];ids=[]
for i,f in enumerate(A):
    mk=sid==i;pop=f['properties']['m0']['pop'];chr_=f['properties']['m0']['chr']/100
    if w[mk].sum()<=0:
        c=polys[i].representative_point();pts.append((c.y,c.x,pop,pop*chr_));ids.append(f['properties']['id']);continue
    sc=pop/w[mk].sum()
    for y,x,ww in zip(cy[mk],cx[mk],w[mk]): pts.append((y,x,ww*sc,ww*sc*chr_));ids.append(f['properties']['id'])
P=np.array(pts);PS=np.array(ids);print('pop points',len(P),round(P[:,2].sum()),round(P[:,3].sum()))
nodes,edges=pickle.load(open(W+'walk.pkl','rb'))
nid=np.fromiter(nodes.keys(),dtype=np.int64);ix={k:i for i,k in enumerate(nid)}
N=np.array([nodes[k] for k in nid]);E=np.array([(ix[a],ix[b],d) for a,b,d in edges])
n=len(N);M=coo_matrix((np.r_[E[:,2],E[:,2]],(np.r_[E[:,0],E[:,1]].astype(int),np.r_[E[:,1],E[:,0]].astype(int))),shape=(n,n)).tocsr()
SC=np.array([110950.,110600.]);kt=cKDTree(N*SC)
def snap(la,lo): d,i=kt.query(np.c_[la,lo]*SC);return i,d
pn,pd=snap(P[:,0],P[:,1])
CH=json.load(open(W+'churches.json'));cs=CH
cn,cd=snap(np.array([c['la'] for c in cs]),np.array([c['lo'] for c in cs]))
print('snap median m: pop',np.median(pd),'church',np.median(cd))
uniq=sorted(set(cn.tolist()));Dm=dijkstra(M,indices=uniq,limit=1600);col={u:k for k,u in enumerate(uniq)}
pdc=np.minimum(pd,300);res={}
for LIM in (800,1200,1600):
    reach=[]
    for j in range(len(cs)):
        d=Dm[col[cn[j]]][pn]+pdc+min(cd[j],300);mm=np.where(d<=LIM)[0];reach.append((mm,d[mm]))
    out={}
    for wcol,tag in ((2,''),(3,'c')):
        Rj=np.array([1/max(P[mm,wcol].sum(),1) for mm,_ in reach]);Ai=np.zeros(len(P));nearest=np.full(len(P),np.inf)
        for j,(mm,d) in enumerate(reach): Ai[mm]+=Rj[j];nearest[mm]=np.minimum(nearest[mm],d)
        for s in set(PS):
            mk=PS==s;ww=P[mk,wcol];tot=ww.sum();acc=(Ai[mk]*ww).sum()/tot if tot>0 else 0
            o=out.setdefault(s,{});o[tag+'ppc']=(1/acc if acc>0 else None)
            if tag=='': o['beyond']=100*ww[nearest[mk]>LIM].sum()/tot
        if tag=='':
            b=100*P[nearest>LIM,2].sum()/P[:,2].sum();out['_all']=dict(beyond=b,res=float(P[nearest>LIM,2].sum()))
    res[str(LIM)]=out;print(LIM,'beyond %',round(out['_all']['beyond'],1))
json.dump(res,open(W+'access.json','w'));np.save(W+'pop_pts.npy',P)
