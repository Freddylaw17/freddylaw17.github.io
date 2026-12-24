# walking-network distance from each neighbourhood to the nearest church (any, and per family)
import pickle,json,numpy as np,math
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
import shapely.wkb as W
D=pickle.load(open('/tmp/ist/osm.pkl','rb'))
M=pickle.load(open('/tmp/ist/mah.pkl','rb'))
C=json.load(open('/tmp/ist/churches.json'))['cong']
ids=list(D['nodes'].keys());idx={k:i for i,k in enumerate(ids)}
xy=np.array([D['nodes'][k] for k in ids])
e=np.array([(idx[a],idx[b],d) for a,b,d in D['edges']])
n=len(ids)
G=coo_matrix((np.r_[e[:,2],e[:,2]],(np.r_[e[:,0],e[:,1]].astype(int),np.r_[e[:,1],e[:,0]].astype(int))),shape=(n,n)).tocsr()
sc=np.array([1,0.755])
T=cKDTree(xy*sc)
def snap(la,lo):
    d,i=T.query([la*sc[0],lo*sc[1]]);return i,d*111132
mp=[]
for name,dist,g,pop,t in M['mah']:
    p=W.loads(g).representative_point(); mp.append((p.y,p.x))
mi=[snap(la,lo) for la,lo in mp]
out={}
fams={'any':None,'O':'O','A':'A','C':'C','P':'P'}
for key,f in fams.items():
    cs=[c for c in C if c['la'] is not None and (f is None or c['g']==f)]
    src=list({snap(c['la'],c['lo'])[0] for c in cs})
    dd=dijkstra(G,directed=False,indices=src,min_only=True,limit=60000)
    cxy=np.array([[c['la'],c['lo']] for c in cs])
    res=[]
    for (la,lo),(i,off) in zip(mp,mi):
        line=float(np.min(np.hypot((cxy[:,0]-la)*111132,(cxy[:,1]-lo)*84000)))
        net=dd[i]+off
        if not np.isfinite(net) or net>3*line+2000: net=None
        res.append((round(line/1000,2),None if net is None else round(net/1000,2)))
    out[key]=res
    print(key,len(cs),sum(1 for r in res if r[1] is None))
pickle.dump(out,open('/tmp/ist/access.pkl','wb'))
