# one pass over the Saudi extract: level-9 municipalities, level-10 districts, metro lines/stations, churches(any), drive network (Riyadh-Eastern Province corridor)
import osmium,json,pickle,sys
from shapely import wkb as W
BB=(24.2,46.2,25.3,47.4)   # Riyadh city box
CB=(24.0,46.0,26.6,50.4)   # corridor box to the King Fahd Causeway
inb=lambda la,lo,b:b[0]<=la<=b[2] and b[1]<=lo<=b[3]
FAST={'motorway','motorway_link','trunk','trunk_link','primary','primary_link'}
CITY={'secondary','secondary_link','tertiary','tertiary_link','unclassified','residential','living_street'}
fab=osmium.geom.WKBFactory()
mun=[];dist=[];rail=[];st=[];ch=[];edges=[]
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if not n.location.valid() or not inb(n.location.lat,n.location.lon,BB):return
        if (t.get('railway') in('station','halt') or t.get('public_transport')=='station'):
            st.append((n.location.lat,n.location.lon,{x.k:x.v for x in t}))
        if t.get('amenity')=='place_of_worship' and t.get('religion') not in (None,'muslim'):
            ch.append((n.location.lat,n.location.lon,{x.k:x.v for x in t}))
    def way(s,w):
        t=w.tags;hw=t.get('highway')
        rw=t.get('railway')
        if hw is None and rw is None:return
        try: pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
        except Exception: return
        if not pts:return
        if rw in('subway','light_rail','rail') and inb(pts[0][1],pts[0][2],BB):
            rail.append(({x.k:x.v for x in t},[(lo,la) for _,la,lo in pts]))
        if hw in FAST or (hw in CITY and inb(pts[0][1],pts[0][2],BB)):
            if not inb(pts[0][1],pts[0][2],CB):return
            if t.get('access') in('private','no'):return
            ow=t.get('oneway')=='yes' or hw in('motorway','motorway_link')
            edges.append((ow,[(a,la,lo) for a,la,lo in pts]))
    def area(s,a):
        t=a.tags
        if t.get('boundary')!='administrative' or t.get('admin_level') not in('9','10'):return
        try: g=W.loads(fab.create_multipolygon(a),hex=True)
        except Exception: return
        c=g.representative_point()
        if not inb(c.y,c.x,BB):return
        (mun if t.get('admin_level')=='9' else dist).append(({x.k:x.v for x in t},g.wkt))
H().apply_file(sys.argv[1],locations=True)
pickle.dump(dict(mun=mun,dist=dist,rail=rail,st=st,ch=ch,edges=edges),open('/tmp/rx/osm.pkl','wb'))
print(len(mun),len(dist),len(rail),len(st),len(ch),len(edges))
