# one pass over the Marmara extract: Istanbul admin areas (4/6/8), Christian places of worship, walk/drive network, rail + ferry
import osmium,json,math,pickle,shapely.wkb as wkblib
BB=(40.78,27.95,41.62,29.98)
inb=lambda la,lo:BB[0]<=la<=BB[2] and BB[1]<=lo<=BB[3]
WALK={'motorway':0,'motorway_link':0,'trunk':1,'trunk_link':1,'primary':1,'primary_link':1,'secondary':1,'secondary_link':1,'tertiary':1,'tertiary_link':1,'unclassified':1,'residential':1,'living_street':1,'service':1,'pedestrian':1,'footway':1,'path':1,'steps':1,'track':1,'cycleway':1}
wf=osmium.geom.WKBFactory()
adm=[];pow_=[];nodes={};edges=[];rail=[];st=[];routes=[];fer=[]
def T(t): return {x.k:x.v for x in t}
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if not inb(n.location.lat,n.location.lon): return
        if t.get('religion')=='christian' or (t.get('amenity')=='place_of_worship' and t.get('religion') in (None,'christian')) or t.get('building') in ('church','chapel','cathedral'):
            pow_.append(('n',n.id,n.location.lat,n.location.lon,T(t)))
        if (t.get('railway') in('station','halt','tram_stop') or t.get('public_transport')=='station' or t.get('amenity')=='ferry_terminal'):
            st.append((n.location.lat,n.location.lon,T(t)))
    def way(s,w):
        t=w.tags
        try: pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
        except Exception: return
        if not pts or not inb(pts[0][1],pts[0][2]): return
        hw=t.get('highway')
        if hw in WALK and WALK[hw] and t.get('access') not in('private','no') and t.get('foot')!='no':
            for (a,la1,lo1),(b,la2,lo2) in zip(pts,pts[1:]):
                nodes[a]=(la1,lo1);nodes[b]=(la2,lo2)
                edges.append((a,b,math.hypot((la1-la2)*111132,(lo1-lo2)*111320*0.755)))
        if t.get('railway') in('subway','light_rail','tram','monorail','rail','funicular','narrow_gauge') and t.get('service') is None:
            rail.append(([(p[1],p[2]) for p in pts],T(t)))
        if t.get('route')=='ferry':
            fer.append(([(p[1],p[2]) for p in pts],T(t)))
    def area(s,a):
        t=a.tags
        if t.get('boundary')=='administrative' and t.get('admin_level') in('4','6','8'):
            try: g=wkblib.loads(wf.create_multipolygon(a),hex=True)
            except Exception as e: return
            c=g.representative_point()
            if not inb(c.y,c.x): return
            adm.append((t.get('admin_level'),t.get('name',''),T(t),g.wkb,a.orig_id(),a.from_way()))
        if (t.get('amenity')=='place_of_worship' and t.get('religion') in(None,'christian')) or t.get('religion')=='christian' or t.get('building') in('church','chapel','cathedral'):
            try: g=wkblib.loads(wf.create_multipolygon(a),hex=True)
            except Exception: return
            c=g.representative_point()
            if not inb(c.y,c.x): return
            pow_.append(('w' if a.from_way() else 'r',a.orig_id(),c.y,c.x,T(t)))
    def relation(s,r):
        t=r.tags
        if t.get('type')=='route' and t.get('route') in('subway','light_rail','tram','monorail','train','funicular','ferry'):
            routes.append((T(t),[m.ref for m in r.members if m.type=='w']))
H().apply_file('/tmp/ist/raw/marmara.osm.pbf',locations=True,idx='flex_mem')
pickle.dump(dict(adm=adm,pow=pow_,nodes=nodes,edges=edges,rail=rail,st=st,routes=routes,fer=fer),open('/tmp/ist/osm.pkl','wb'))
from collections import Counter
print(Counter(a[0] for a in adm),len(pow_),len(nodes),len(edges),len(rail),len(st),len(routes),len(fer))
