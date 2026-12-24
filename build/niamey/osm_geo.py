# Second OSM pass (Niger extract, download.openstreetmap.fr, Dec 2026): admin polygons (levels 4-10) in the Niamey box,
# drivable road graph, river Niger.
import osmium,sys,json,pickle
from shapely import wkb as W
W0,S0,E0,N0=1.85,13.30,2.40,13.75
fab=osmium.geom.WKBFactory()
DRIVE={'motorway','trunk','primary','secondary','tertiary','unclassified','residential','motorway_link','trunk_link','primary_link','secondary_link','tertiary_link','living_street','service','road','track'}
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.adm=[];s.edges=[];s.nodes={};s.water=[]
    def inb(s,lo,la): return W0<lo<E0 and S0<la<N0
    def way(s,w):
        t={x.k:x.v for x in w.tags};h=t.get('highway')
        if h not in DRIVE or t.get('access') in ('private','no') or t.get('service') in ('parking_aisle','driveway'): return
        try: pts=[(n.ref,n.location.lon,n.location.lat) for n in w.nodes]
        except Exception: return
        if not any(s.inb(lo,la) for _,lo,la in pts): return
        ow=t.get('oneway')=='yes' or h in ('motorway','motorway_link') or t.get('junction')=='roundabout'
        for (a,x1,y1),(b,x2,y2) in zip(pts,pts[1:]):
            s.nodes[a]=(x1,y1);s.nodes[b]=(x2,y2);s.edges.append((a,b,ow,h))
    def area(s,a):
        t={x.k:x.v for x in a.tags}
        adm=t.get('boundary')=='administrative' and not a.from_way() or (t.get('boundary')=='administrative' and t.get('admin_level'))
        wat=t.get('natural')=='water' or t.get('waterway')=='riverbank' or t.get('water')=='river'
        if not (adm or wat): return
        try: g=W.loads(fab.create_multipolygon(a),hex=True)
        except Exception: return
        c=g.representative_point()
        if not s.inb(c.x,c.y): return
        if adm: s.adm.append(dict(id=a.orig_id(),w=a.from_way(),lv=t.get('admin_level'),n=t.get('name'),fr=t.get('name:fr'),ref=t.get('ref'),g=g))
        elif g.area>2e-6: s.water.append(g)
h=H();h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
pickle.dump(dict(adm=h.adm,edges=h.edges,nodes=h.nodes,water=h.water),open('/tmp/nia/work/osmgeo.pkl','wb'))
print('adm',len(h.adm),'edges',len(h.edges),'water',len(h.water))
for a in h.adm: print(a['lv'],a['n'],a['ref'],round(a['g'].area*111*108,2))
