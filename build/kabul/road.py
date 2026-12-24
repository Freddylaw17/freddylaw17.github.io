# road distance from every hexagon centre to the nearest public church in Peshawar, over OSM roads (Afghan extract + HOT Pakistan roads, joined by coordinates)
import pickle,heapq,math,json
import numpy as np
from scipy.spatial import cKDTree
O=pickle.load(open('/tmp/kb/osm.pkl','rb'));A=pickle.load(open('/tmp/kb/areas.pkl','rb'))
def hv(a,b,c,d):
    R=6371.0088;p1,p2=math.radians(a),math.radians(c);dp=p2-p1;dl=math.radians(d-b)
    return 2*R*math.asin(math.sqrt(math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2))
E=[(ow,[(round(la,6),round(lo,6)) for _,la,lo in pts]) for ow,pts in O['edges']]
for f in json.load(open('/tmp/kb/raw/hot/pkroads/pkroads.geojson'))['features']:
    t=f['properties'].get('tags',f['properties']);g=f['geometry']
    if g['type']!='LineString' or 'highway' not in t:continue
    L=[g['coordinates']]
    for l in L:E.append((t.get('oneway')=='yes' or str(t.get('highway','')).startswith('motorway'),[(round(y,6),round(x,6)) for x,y in l]))
radj={}
for ow,pts in E:
    for a,b in zip(pts,pts[1:]):
        w=hv(*a,*b);radj.setdefault(b,[]).append((a,w))
        if not ow: radj.setdefault(a,[]).append((b,w))
ids=list(radj);xy=np.array(ids);kd=cKDTree(xy);print('nodes',len(ids))
CH={'PK1':(34.00531,71.57123),'PK2':(33.99885,71.53076)}
dist={};lab={};h=[]
for k,c in CH.items():
    d,i=kd.query(c);heapq.heappush(h,(hv(*c,*ids[i]),ids[i],k))
while h:
    dd,n,k=heapq.heappop(h)
    if n in dist:continue
    dist[n]=dd;lab[n]=k
    for m,w in radj.get(n,()):
        if m not in dist:heapq.heappush(h,(dd+w,m,k))
city=[n for n in dist if 34.3<=n[0]<=34.75 and 68.9<=n[1]<=69.5];print('reached',len(dist),'city nodes reached',len(city))
kd2=cKDTree(np.array(city));res=[]
# Torkham crossing check: nearest reached node to 34.1066,71.0955
d,i=kd.query((34.1066,71.0955));print('torkham node reached',ids[i] in dist,round(dist.get(ids[i],-1),1))
for x in A['hex']:
    la,lo=x['pc'];dd,j=kd2.query((la,lo));n=city[j]
    res.append(dict(road=round(dist[n]+hv(la,lo,*n),1),site=lab[n],snap=round(hv(la,lo,*n),2)))
json.dump(res,open('/tmp/kb/road.json','w'))
r=[x['road'] for x in res];print(min(r),max(r),set(x['site'] for x in res),max(x['snap'] for x in res))
