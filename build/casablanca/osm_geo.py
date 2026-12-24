# Second OSM pass (Algeria extract, download.openstreetmap.fr, Dec 2026): wilaya 16 + commune polygons (admin_level 8),
# drivable road graph in the Algiers box, metro/tram/rail lines and stations.
import osmium,sys,json,pickle
from shapely import wkb as W
W0,S0,E0,N0=-7.90,33.35,-7.25,33.80
fab=osmium.geom.WKBFactory()
DRIVE={'motorway','trunk','primary','secondary','tertiary','unclassified','residential','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link','living_street','service','road'}
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.adm=[];s.edges=[];s.nodes={};s.lines=[];s.st=[]
    def inb(s,lo,la): return W0<lo<E0 and S0<la<N0
    def node(s,n):
        t={x.k:x.v for x in n.tags}
        if (t.get('railway') in ('station','halt','tram_stop') or t.get('public_transport')=='station' or t.get('station')) and s.inb(n.location.lon,n.location.lat):
            s.st.append(dict(la=n.location.lat,lo=n.location.lon,t=t))
    def way(s,w):
        t={x.k:x.v for x in w.tags};h=t.get('highway')
        try: pts=[(n.ref,n.location.lon,n.location.lat) for n in w.nodes]
        except Exception: return
        if not any(s.inb(lo,la) for _,lo,la in pts): return
        if h in DRIVE and t.get('access') not in ('private','no') and t.get('service') not in ('parking_aisle','driveway'):
            ow=t.get('oneway')=='yes' or h in ('motorway','motorway_link') or t.get('junction')=='roundabout'
            for (a,x1,y1),(b,x2,y2) in zip(pts,pts[1:]):
                s.nodes[a]=(x1,y1);s.nodes[b]=(x2,y2);s.edges.append((a,b,ow))
        r=t.get('railway')
        if r in ('subway','tram','rail','light_rail','funicular') and t.get('service') not in ('yard','siding','spur'):
            s.lines.append(dict(r=r,n=t.get('name:fr') or t.get('name') or '',c=[(lo,la) for _,lo,la in pts]))
    def area(s,a):
        t={x.k:x.v for x in a.tags}
        if a.from_way() or t.get('boundary')!='administrative' or t.get('admin_level') not in ("4","5","6","7","8","9","10"): return
        try: g=W.loads(fab.create_multipolygon(a),hex=True)
        except Exception: return
        c=g.representative_point()
        if not s.inb(c.x,c.y): return
        s.adm.append(dict(id=a.orig_id(),lv=t.get('admin_level'),n=t.get('name'),fr=t.get('name:fr'),ar=t.get('name:ar'),en=t.get('name:en'),ref=t.get('ref'),g=g))
h=H();h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
pickle.dump(dict(adm=h.adm,edges=h.edges,nodes=h.nodes,lines=h.lines,st=h.st),open('/tmp/cas/work/osmgeo.pkl','wb'))
print('adm',len(h.adm),'edges',len(h.edges),'lines',len(h.lines),'st',len(h.st))
