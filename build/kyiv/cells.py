# residents on WorldPop R2025A 100 m constrained grid (2025), scaled to the official Derzhstat estimate of the present population on 1 Jan 2022 (2,952,301)
import numpy as np,pickle,pandas as pd
from shapely.geometry import Point
from shapely.strtree import STRtree
W='/tmp/ky/';TOTAL=2952301
Z=np.load(W+'raw/wp.npz');T=Z['transform'];a,b,c,d,e,f=T
P=Z['pop2025'];H,Wd=P.shape
AR=pickle.load(open(W+'areas.pkl','rb'))['areas'];G=[x['g'] for x in AR];tr=STRtree(G)
rows,cols=np.nonzero(P>0)
lo=c+(cols+0.5)*a;la=f+(rows+0.5)*e
aid=np.full(len(lo),-1)
for k,(x,y) in enumerate(zip(lo,la)):
    p=Point(x,y)
    for i in tr.query(p):
        if G[i].contains(p): aid[k]=i;break
m=aid>=0
df=pd.DataFrame(dict(id=aid[m],lo=lo[m],la=la[m],p25=P[rows[m],cols[m]],p15=Z['pop2015'][rows[m],cols[m]],
  kid=sum(Z[k][rows[m],cols[m]] for k in ('t00','t01','t05','t10')),old=sum(Z[k][rows[m],cols[m]] for k in ('t65','t70','t75','t80','t85','t90'))))
s=TOTAL/df.p25.sum();print('WorldPop 2025 inside Kyiv',round(df.p25.sum()),'2015',round(df.p15.sum()),'scale',round(s,4))
df['res']=df.p25*s
df.to_pickle(W+'cells.pkl');print(len(df),'cells')
