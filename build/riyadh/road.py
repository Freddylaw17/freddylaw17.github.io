# road distance from every district (population-weighted middle) to the nearest public church in Bahrain, over OSM roads
import pickle,heapq,math,json
import numpy as np
from scipy.spatial import cKDTree
O=pickle.load(open('/tmp/rx/osm.pkl','rb'));A=pickle.load(open('/tmp/rx/areas.pkl','rb'))
E=O['edges']+pickle.load(open('/tmp/rx/bh_edges.pkl','rb'))
def hv(a,b,c,d):
    R=6371.0088;p1,p2=math.radians(a),math.radians(c);dp=p2-p1;dl=math.radians(d-b)
    return 2*R*math.asin(math.sqrt(math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2))
coord={};radj={}
for ow,pts in E:
    for (a,la1,lo1),(b,la2,lo2) in zip(pts,pts[1:]):
        w=hv(la1,lo1,la2,lo2);coord[a]=(la1,lo1);coord[b]=(la2,lo2)
        radj.setdefault(b,[]).append((a,w))          # reversed: travel a->b
        if not ow: radj.setdefault(a,[]).append((b,w))
print('nodes',len(coord))
ids=list(coord);xy=np.array([coord[i] for i in ids]);kd=cKDTree(xy)
CH={'awali':(26.07891,50.54532),'sacred':(26.22733,50.57961),'stchris':(26.22418,50.57832)}
# churches -> nearest node inside Bahrain (lon>50.4)
dist={};lab={};h=[]
for k,(la,lo) in CH.items():
    d,i=kd.query((la,lo),k=20)
    for dd,ii in zip(d,i):
        n=ids[ii]
        if coord[n][1]>50.42: break
    off=hv(la,lo,*coord[n]);heapq.heappush(h,(off,n,k))
while h:
    dd,n,k=heapq.heappop(h)
    if n in dist:continue
    dist[n]=dd;lab[n]=k
    for m,w in radj.get(n,()):
        if m not in dist:heapq.heappush(h,(dd+w,m,k))
print('reached',len(dist))
# district origins: population-weighted middle of Kontur cells, else representative point
from shapely import wkt
res=[]
city=[i for i,n in enumerate(ids) if n in dist and 24.2<=coord[n][0]<=25.3 and 46.2<=coord[n][1]<=47.4]
kd2=cKDTree(xy[city])
for g,cells in zip(A['geoms'],A['cells']):
    s=sum(p for _,_,p in cells)
    if s>0: la=sum(a*p for a,_,p in cells)/s;lo=sum(b*p for _,b,p in cells)/s;src='population grid'
    else: rp=wkt.loads(g).representative_point();la,lo=rp.y,rp.x;src='area'
    dd,j=kd2.query((la,lo));n=ids[city[j]]
    acc=hv(la,lo,*coord[n])
    res.append(dict(pc=[round(la,5),round(lo,5)],pcs=src,road=round(dist[n]+acc,1),site=lab[n],
        line={k:round(hv(la,lo,*v),1) for k,v in CH.items()}))
json.dump(res,open('/tmp/rx/road.json','w'))
r=[x['road'] for x in res];print(min(r),max(r),sorted(set(x['site'] for x in res)))
