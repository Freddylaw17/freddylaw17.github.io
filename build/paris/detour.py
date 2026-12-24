import json,math,random,numpy as np,collections
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
def run(fn):
    E=json.load(open(fn))['elements']
    idx={};xy=[];I=[];J=[];W=[]
    lat0=48.87;kx=111320*math.cos(math.radians(lat0));ky=110540
    def nid(p):
        k=(round(p['lat'],7),round(p['lon'],7))
        if k not in idx: idx[k]=len(xy); xy.append((p['lon']*kx,p['lat']*ky))
        return idx[k]
    for w in E:
        g=w.get('geometry');
        if not g: continue
        ns=[nid(p) for p in g if p]
        for a,b in zip(ns,ns[1:]):
            d=math.dist(xy[a],xy[b]); I+=[a,b];J+=[b,a];W+=[d,d]
    xy=np.array(xy);n=len(xy)
    G=coo_matrix((W,(I,J)),shape=(n,n)).tocsr()
    random.seed(1);src=random.sample(range(n),150)
    Dm=dijkstra(G,indices=src,limit=2500)
    r=[]
    for k,s in enumerate(src):
        e=np.linalg.norm(xy-xy[s],axis=1)
        m=(e>500)&(e<1100)&np.isfinite(Dm[k])
        if m.sum(): r+=list((Dm[k][m]/e[m]))
    r=np.array(r); print(fn,len(E),'ways',n,'nodes','pairs',len(r),'median',np.median(r).round(3),'p25',np.percentile(r,25).round(3),'p75',np.percentile(r,75).round(3))
    # share of points within euclid 950 that are within network 1200
    for s in [900,950,1000]:
        a=b=0
        for k,src_ in enumerate(src):
            e=np.linalg.norm(xy-xy[src_],axis=1); a+=((e<=s)).sum(); b+=((e<=s)&(Dm[k]<=1200)).sum()
            c=((Dm[k]<=1200)).sum()
        print(' euclid',s,'share also <=1200 net',round(b/a,3))
for f in ['c.json','s.json']: run('/tmp/pa/raw/net/'+f)
