# walk network + residential buildings from the Singapore OSM extract
import osmium,json,math,numpy as np
from shapely.geometry import Polygon
WALK_BAD={'motorway','motorway_link','trunk_link','construction','proposed','raceway','bus_guideway','corridor'}
nodes={};edges=[];bld=[]
class H(osmium.SimpleHandler):
    def way(self,w):
        t=w.tags; hw=t.get('highway')
        try:
            if hw and hw not in WALK_BAD and t.get('foot')!='no' and t.get('access') not in ('private','no') and t.get('area')!='yes':
                pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
                for (a,la1,lo1),(b,la2,lo2) in zip(pts,pts[1:]):
                    nodes[a]=(la1,lo1);nodes[b]=(la2,lo2)
                    d=math.hypot((la1-la2)*110574,(lo1-lo2)*111320*0.99972)
                    edges.append((a,b,d))
            b=t.get('building')
            if b in ('apartments','residential','house','terrace','detached','semidetached_house','bungalow','dormitory','condominium') and w.is_closed():
                pts=[(n.location.lon,n.location.lat) for n in w.nodes]
                if len(pts)>=4:
                    p=Polygon(pts); c=p.representative_point()
                    lv=t.get('building:levels','')
                    try: lv=float(lv)
                    except: lv=None
                    bld.append([round(c.y,6),round(c.x,6),round(p.area*1.2e10,1),lv,b,t.get('name','')])
        except osmium.InvalidLocationError: pass
H().apply_file('/tmp/sg/osm/sg.osm.pbf',locations=True)
ids=list(nodes); idx={k:i for i,k in enumerate(ids)}
np.save('/tmp/sg/net/nodes.npy',np.array([nodes[k] for k in ids]))
np.save('/tmp/sg/net/edges.npy',np.array([(idx[a],idx[b],d) for a,b,d in edges]))
json.dump(bld,open('/tmp/sg/net/res_bld.json','w'))
print(len(ids),len(edges),len(bld))
