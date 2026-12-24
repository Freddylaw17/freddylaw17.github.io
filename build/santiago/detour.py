# Street-network detour: ratio of walking distance to straight-line distance, sampled on the OSM walk network.
import pickle,numpy as np,random,math
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
nodes,edges=pickle.load(open('/tmp/sc/work/walk.pkl','rb'))
ids={k:i for i,k in enumerate(nodes)}; xy=np.array([(lo*110300,la*110570) for la,lo in nodes.values()])
I=[ids[a] for a,b,d in edges];J=[ids[b] for a,b,d in edges];Wt=[d for a,b,d in edges]
G=coo_matrix((Wt+Wt,(I+J,J+I)),shape=(len(xy),len(xy))).tocsr()
random.seed(1);src=random.sample(range(len(xy)),300)
D=dijkstra(G,indices=src,limit=2500)
r=[];share=[]
for k,s in enumerate(src):
    e=np.linalg.norm(xy-xy[s],axis=1); m=(e>500)&(e<1100)&np.isfinite(D[k])
    if m.sum()>20: r+=list(D[k][m]/e[m])
r=np.array(r); print('pairs',len(r),'median',np.median(r).round(3),'p25',np.percentile(r,25).round(3),'p75',np.percentile(r,75).round(3))
for s_ in [850,900,950]:
    a=b=0
    for k,s in enumerate(src):
        e=np.linalg.norm(xy-xy[s],axis=1); inn=e<=s_; a+=inn.sum(); b+=(inn&(D[k]<=1200)).sum()
    print('straight',s_,'share within 1200 on foot',round(b/a,3))
