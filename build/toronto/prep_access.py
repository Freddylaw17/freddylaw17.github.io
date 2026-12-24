# Population points: 2021 neighbourhood residents spread over OSM residential buildings (floor area), then the walk network.
import json,pickle,numpy as np
from shapely.geometry import Point,shape,Polygon
from shapely.strtree import STRtree
W='/tmp/tor/work/'
o=pickle.load(open(W+'osm.pkl','rb'))
A=json.load(open(W+'areas.json'))['features'];PP=[shape(f['geometry']) for f in A];T=STRtree(PP)
RP=[Polygon([(b,a) for a,b in r]).buffer(0) for r in o['resi'] if len(r)>3];RT=STRtree(RP)
RES={'house','detached','semidetached_house','terrace','residential','apartments','bungalow','dormitory'}
pts=[];own=[]
for la,lo,ar,bt,lv in o['bld']:
    if ar<35 or bt in ('garage','garages','shed','roof','commercial','industrial','retail','office','church','school','warehouse','hospital','university','college','construction','parking','service','public','civic','hotel','train_station','transportation','greenhouse','kiosk','hut','carport'): continue
    p=Point(lo,la)
    if bt not in RES:
        if bt!='yes' or not any(RP[i].contains(p) for i in RT.query(p)): continue
        if ar>3000: continue
    try: L=float(lv)
    except: L=None
    if L is None: L=2 if bt in('house','detached','semidetached_house','terrace','bungalow','yes') else (3 if ar<600 else 8)
    k=next((i for i in T.query(p) if PP[i].contains(p)),None)
    if k is None: continue
    pts.append((la,lo,ar*min(L,60)));own.append(k)
pts=np.array(pts);own=np.array(own)
P=[];S=[]
for k,f in enumerate(A):
    pop=f['properties']['m0']['pop'];m=own==k
    if m.sum()==0:
        c=PP[k].representative_point();P.append([c.y,c.x,pop]);S.append(f['properties']['id']);continue
    w=pts[m,2];P+= [[a,b,pop*x/w.sum()] for a,b,x in zip(pts[m,0],pts[m,1],w)];S+=[f['properties']['id']]*int(m.sum())
P=np.array(P);np.save(W+'pop_pts.npy',P);np.save(W+'pop_sa2.npy',np.array(S))
print('pop points',len(P),'pop',P[:,2].sum(),'areas without buildings',sum(1 for k in range(len(A)) if (own==k).sum()==0))
nodes,edges=pickle.load(open(W+'walk.pkl','rb'))
ids=np.fromiter(nodes.keys(),dtype=np.int64);ix={k:i for i,k in enumerate(ids)}
N=np.array([nodes[k] for k in ids]);E=np.array([(ix[a],ix[b],d) for a,b,d in edges])
np.save(W+'nodes.npy',N);np.save(W+'edges.npy',E);print('net',N.shape,E.shape)
