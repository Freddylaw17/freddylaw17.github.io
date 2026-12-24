# one pass over the Afghanistan extract: Kabul admin areas (levels 5,7), places, roads (city + corridor to Torkham), historic chapel check
import osmium,pickle,sys
from shapely import wkb as W
BB=(34.30,68.90,34.75,69.50)   # Kabul city box
CB=(33.95,68.85,34.80,71.20)   # corridor box to Torkham
inb=lambda la,lo,b:b[0]<=la<=b[2] and b[1]<=lo<=b[3]
FAST={'motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link'}
CITY={'tertiary','tertiary_link','unclassified','residential','living_street','service','road','track'}
fab=osmium.geom.WKBFactory()
adm=[];edges=[];places=[];rels=[]
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if n.location.valid() and 'place' in t and inb(n.location.lat,n.location.lon,BB):
            places.append((n.location.lat,n.location.lon,{x.k:x.v for x in t}))
    def relation(s,r):
        t=r.tags
        if t.get('boundary')=='administrative' and 'District' in (t.get('name:en') or t.get('name') or ''): rels.append((r.id,{x.k:x.v for x in t}))
    def way(s,w):
        hw=w.tags.get('highway')
        if hw is None:return
        try: pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
        except Exception: return
        if not pts or not inb(pts[0][1],pts[0][2],CB):return
        if hw in FAST or (hw in CITY and inb(pts[0][1],pts[0][2],BB)):
            if w.tags.get('access') in('private','no'):return
            ow=w.tags.get('oneway')=='yes' or hw in('motorway','motorway_link')
            edges.append((ow,pts))
    def area(s,a):
        t=a.tags
        if t.get('boundary')!='administrative' or t.get('admin_level') not in('5','6','7','8'):return
        try: g=W.loads(fab.create_multipolygon(a),hex=True)
        except Exception as e: print('fail',dict(t).get('name:en'),e);return
        c=g.representative_point()
        if not inb(c.y,c.x,BB):return
        adm.append(({x.k:x.v for x in t},g.wkt))
H().apply_file(sys.argv[1],locations=True)
pickle.dump(dict(adm=adm,edges=edges,places=places,rels=rels),open('/tmp/kb/osm.pkl','wb'))
print(len(adm),len(edges),len(places))
for r in rels:
    if 'Kabul' in str(r) or 'th District' in str(r) or 'District' in r[1].get('name:en',''): pass
print([ (i,t.get('name:en'),t.get('admin_level')) for i,t in rels if '14' in (t.get('name:en') or '')+(t.get('name') or '')])
