import pickle,numpy as np,math,json,collections
from scipy.spatial import cKDTree
W='/tmp/pa/'
areas=pickle.load(open(W+'areas.pkl','rb')); C=pickle.load(open(W+'cong.pkl','rb'))['cong']
lat0=48.86;KX=111320*math.cos(math.radians(lat0));KY=110540
def xy(la,lo): return (lo*KX,la*KY)
# residents spread evenly on a 75 m grid inside each IRIS (fallback: one point)
pts=[];pw=[];pa=[]
for i,a in enumerate(areas):
    pop=a['m']['pop']
    if pop<=0: continue
    g=a['geom'];x0,y0,x1,y1=g.bounds
    st=75/KY; stx=75/KX
    from shapely import vectorized
    xs=np.arange(x0+stx/2,x1,stx); ys=np.arange(y0+st/2,y1,st)
    X,Y=np.meshgrid(xs,ys); X=X.ravel();Y=Y.ravel()
    m=vectorized.contains(g,X,Y) if len(X) else np.array([],bool)
    if m.sum()==0:
        c=g.representative_point(); X=np.array([c.x]);Y=np.array([c.y]);m=np.array([True])
    X=X[m];Y=Y[m]
    for x,y in zip(X,Y): pts.append(xy(y,x)); pw.append(pop/len(X)); pa.append(i)
pts=np.array(pts);pw=np.array(pw);pa=np.array(pa)
# straight-line limit equal to 1,200 m on foot: detour 1.23 in Paris, 1.34 in the inner ring (OSM network samples)
lim=np.array([1200/1.23 if areas[i]['com'].startswith('75') else 1200/1.34 for i in pa])
cx=np.array([xy(c['la'],c['lo']) for c in C])
def run(scale=1.0):
    T=cKDTree(pts); L=lim*scale
    # supply: each church shared among residents who can reach it (use resident-side limit)
    near=T.query_ball_point(cx,r=L.max())
    R=np.zeros(len(C))
    pairs=[]
    for j,ix in enumerate(near):
        ix=np.array(ix,dtype=int)
        if len(ix)==0: continue
        d=np.hypot(*(pts[ix]-cx[j]).T); ok=ix[d<=L[ix]]
        R[j]=1/pw[ok].sum() if len(ok) else 0
        pairs.append((j,ok))
    A=np.zeros(len(pts))
    for j,ok in pairs: A[ok]+=R[j]
    return A
A=run()
res={}
for k,sc in [('main',1.0),('800',800/1200),('1600',1600/1200)]:
    A=run(sc)
    agg=collections.defaultdict(lambda:[0,0,0])
    for i,a,w in zip(pa,A,pw):
        g=agg[i]; g[0]+=w; g[1]+=w*a; g[2]+=w*(a==0)
    res[k]={i:(g[0]/g[1] if g[1]>0 else None, 100*g[2]/g[0]) for i,g in agg.items()}
tot=sum(pw); 
A=run(); print('residents beyond 15-min walk %',round(100*pw[A==0].sum()/tot,1), 'points',len(pts))
pickle.dump(res,open(W+'access.pkl','wb'))
