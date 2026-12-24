"""Church building access v2: WorldPop 2020 100 m population (scaled to 2020 census per subdistrict) + OSM walking network.
Outputs data/streets_church_access_v2.csv and data/sensitivity_v2.csv. Shenshan excluded."""
import json,csv,math,glob,numpy as np
from shapely.geometry import shape,Point
from shapely.prepared import prep
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra,connected_components
D='../data/'; W='/tmp/claude-0/sz/'
LAT0=22.65; KX=111.32*math.cos(math.radians(LAT0)); KY=110.57
xy=lambda lon,lat:(lon*KX,lat*KY)
# --- network
idx={}; ei=[];ej=[];ew=[]
for f in sorted(glob.glob(W+'roads/r*.json')):
    for w in json.load(open(f))['elements']:
        ns=w.get('nodes'); g=w.get('geometry')
        if not ns or not g: continue
        for k in range(len(ns)-1):
            a,b=ns[k],ns[k+1]; ga,gb=g[k],g[k+1]
            if ga is None or gb is None: continue
            ia=idx.setdefault(a,(len(idx),ga['lon'],ga['lat']))[0]; ib=idx.setdefault(b,(len(idx),gb['lon'],gb['lat']))[0]
            d=math.hypot((ga['lon']-gb['lon'])*KX,(ga['lat']-gb['lat'])*KY)
            ei.append(ia);ej.append(ib);ew.append(d)
N=len(idx); P=np.zeros((N,2))
for _,(i,lo,la) in idx.items(): P[i]=xy(lo,la)
G=coo_matrix((ew,(ei,ej)),shape=(N,N)).tocsr(); G=G.maximum(G.T)
nc,lab=connected_components(G,directed=False); big=np.bincount(lab).argmax(); keep=np.where(lab==big)[0]
tree=cKDTree(P[keep]); print('nodes',N,'edges',len(ew),'main component',len(keep))
def snap(pts):
    d,i=tree.query(pts); return d,keep[i]
# --- population cells
B=json.load(open(D+'boundaries_osm_2026-11-26.geojson'))
cen={r['name_zh']:int(r['pop2020']) for r in csv.DictReader(open(D+'streets_census2020.csv',encoding='utf-8-sig')) if r['level']=='street'}
streets=[(f['properties']['name_zh'],f['properties']['district_zh'],shape(f['geometry'])) for f in B['features'] if f['properties']['level']=='street' and f['properties']['district_zh']!='深汕合作区']
A=np.load(W+'wp2020.npy'); t=eval(open(W+'wp2020_tf.txt').read()); a0,_,c0,_,e0,f0=t
rows,cols=np.nonzero(A>0); lon=c0+(cols+.5)*a0; lat=f0+(rows+.5)*e0; val=A[rows,cols]
cells=[]  # (street, x,y, pop)
for n,d,g in streets:
    pg=prep(g); mn=g.bounds
    m=(lon>=mn[0])&(lon<=mn[2])&(lat>=mn[1])&(lat<=mn[3])
    pts=[(lo,la,v) for lo,la,v in zip(lon[m],lat[m],val[m]) if pg.contains(Point(lo,la))]
    s=sum(v for *_,v in pts)
    if s<=0: c=g.representative_point(); pts=[(c.x,c.y,1.0)]; s=1.0
    k=cen[n]/s; cells+=[(n,lo,la,v*k) for lo,la,v in pts]
C=np.array([xy(lo,la) for _,lo,la,_ in cells]); Wt=np.array([c[3] for c in cells]); Sn=[c[0] for c in cells]
cd,cn=snap(C); print('cells',len(cells),'median snap m',round(1000*np.median(cd)))
# --- churches
ch=[(float(r['lng']),float(r['lat']),r['category'],r['name_zh']) for r in csv.DictReader(open(D+'churches_all.csv',encoding='utf-8-sig')) if '深汕' not in r['district_zh']]
H=np.array([xy(lo,la) for lo,la,*_ in ch]); hd,hn=snap(H)
LIM=5.0
Dn=dijkstra(G,directed=False,indices=hn,limit=LIM)   # churches x nodes
DW=Dn[:,cn]+cd[None,:]+hd[:,None]                    # walking km church x cell
DE=np.hypot(H[:,None,0]-C[None,:,0],H[:,None,1]-C[None,:,1])  # straight km
print('median detour (walk/straight, pairs<3km):',round(float(np.median((DW/DE)[(DE<3)&(DE>0.2)&np.isfinite(DW)])),2))
def gauss(d,d0):
    g=(np.exp(-.5*(d/d0)**2)-math.exp(-.5))/(1-math.exp(-.5)); g[~(d<=d0)]=0; return g
streetsN=[s[0] for s in streets]; sid={n:i for i,n in enumerate(streetsN)}; S=np.array([sid[s] for s in Sn])
def run(Dm,d0,thr,mask=None):
    Dm=Dm if mask is None else Dm[mask]
    g=gauss(Dm,d0); R=1/np.maximum((g*Wt).sum(1),1e-9); a=(g*R[:,None]).sum(0)*1e5
    far=(np.nanmin(np.where(np.isfinite(Dm),Dm,99),axis=0)>thr)
    acc=np.bincount(S,Wt*a,len(streetsN))/np.bincount(S,Wt,len(streetsN))
    bey=100*np.bincount(S,Wt*far,len(streetsN))/np.bincount(S,Wt,len(streetsN))
    near=np.minimum(np.nanmin(np.where(np.isfinite(Dm),Dm,LIM),axis=0),LIM)
    md=np.bincount(S,Wt*near,len(streetsN))/np.bincount(S,Wt,len(streetsN))
    return acc,bey,md
def pct(v):
    v=np.asarray(v); return np.array([100*((v<x).sum()+0.5*((v==x).sum()-1))/(len(v)-1) for x in v])
def index(acc,bey,md): return (pct(-acc)+pct(bey)+pct(md))/3
base=run(DW,3.0,1.0); I0=index(*base)
from scipy.stats import spearmanr
sens=[]
for lab_,Dm,d0,thr,msk in [('walk 3km/1km (base)',DW,3,1,None),('walk 2km/1km',DW,2,1,None),('walk 4km/1km',DW,4,1,None),('walk 3km/0.8km',DW,3,.8,None),('walk 3km/1.2km',DW,3,1.2,None),
   ('straight 3km/1km',DE,3,1,None),('walk, without map-only churches',DW,3,1,np.array([c[2] in ('reg','med') for c in ch]))]:
    I=index(*run(Dm,d0,thr,msk)); rho=spearmanr(I,I0).correlation
    top=set(np.argsort(-I)[:15]); top0=set(np.argsort(-I0)[:15])
    sens.append(dict(variant=lab_,spearman_vs_base=round(rho,3),top15_overlap=len(top&top0),city_pct_beyond=round(float((Wt*(np.nanmin(np.where(np.isfinite(Dm if msk is None else Dm[msk]),(Dm if msk is None else Dm[msk]),99),axis=0)>thr)).sum()/Wt.sum()*100),1)))
    sens[-1]['_I']=I
f=csv.DictWriter(open(D+'sensitivity_v2.csv','w',newline='',encoding='utf-8-sig'),fieldnames=['variant','spearman_vs_base','top15_overlap','city_pct_beyond']); f.writeheader(); f.writerows([{k:v for k,v in s.items() if k!='_I'} for s in sens])
Is=np.array([s['_I'] for s in sens]); rk=np.array([(-x).argsort().argsort()+1 for x in Is])
inside=np.zeros(len(streetsN),int)
for lo,la,*_ in ch:
    for i,(n,d,g) in enumerate(streets):
        if g.contains(Point(lo,la)): inside[i]+=1
acc,bey,md=base; b8=run(DW,3,.8)[1]
order=np.argsort(-I0); rank=np.empty(len(I0),int)
for r_,i in enumerate(order,1): rank[i]=r_
out=[dict(name_zh=n,district_zh=streets[i][1],pop2020=cen[n],churches_in_street=int(inside[i]),access_3km_walk_per_100k=round(float(acc[i]),3),
   pct_beyond_1km_walk=round(float(bey[i]),1),pct_beyond_800m_walk=round(float(b8[i]),1),mean_walk_km_nearest=round(float(md[i]),2),building_access_index=round(float(I0[i]),1),rank=int(rank[i]),
   rank_min=int(rk[:,i].min()),rank_max=int(rk[:,i].max())) for i,n in enumerate(streetsN)]
f=csv.DictWriter(open(D+'streets_church_access_v2.csv','w',newline='',encoding='utf-8-sig'),fieldnames=list(out[0])); f.writeheader(); f.writerows(out)
P0=Wt.sum(); print('city beyond 1 km walk %.1f%%  800 m %.1f%%'%(100*(Wt*(np.nanmin(np.where(np.isfinite(DW),DW,99),0)>1)).sum()/P0,100*(Wt*(np.nanmin(np.where(np.isfinite(DW),DW,99),0)>.8)).sum()/P0))
for s in sens: print(s['variant'],s['spearman_vs_base'],s['top15_overlap'],s['city_pct_beyond'])
print('distinct index values',len(set(np.round(I0,1))),'of',len(I0))
for o in sorted(out,key=lambda o:o['rank'])[:10]: print(o)
