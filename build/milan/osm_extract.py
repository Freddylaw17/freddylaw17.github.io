# one pass over the Lombardy OSM cut: Christian places of worship, rail/metro/tram stations and lines, admin boundaries,
# addresses with postcodes (CAP -> NIL), walking network inside the City of Milan box
import osmium,json,math,numpy as np,collections
from shapely import wkb
F='/tmp/mil/raw/lomb.osm.pbf';O='/tmp/mil/'
S,N,W,E_=45.36,45.56,9.00,9.32
def inb(la,lo,m=0): return S-m<la<N+m and W-m<lo<E_+m
WALK_BAD={'motorway','motorway_link','trunk','trunk_link','construction','proposed','raceway','bus_guideway','corridor','platform','abandoned','razed','bridleway'}
wkbf=osmium.geom.WKBFactory()
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__();s.pow=[];s.st=[];s.addr={};s.ways={};s.rels=[];s.adm=[];s.nodes={};s.edges=[];s.other=[];s.res=[]
    def node(s,n):
        if not len(n.tags): return
        la,lo=n.location.lat,n.location.lon
        if not inb(la,lo,0.02): return
        t={x.k:x.v for x in n.tags}
        if t.get('amenity')=='place_of_worship': s._pow('n',n.id,la,lo,t)
        if 'addr:housenumber' in t and 'addr:street' in t: s.addr[(t.get('addr:postcode',''),t['addr:street'],t['addr:housenumber'])]=(la,lo)
        if t.get('railway') in ('station','halt','tram_stop') or t.get('public_transport')=='station':
            s.st.append((round(la,6),round(lo,6),t.get('name',''),t.get('railway',''),t.get('station',''),t.get('network',''),t.get('operator',''),t.get('subway',''),t.get('train','')))
    def _pow(s,k,i,la,lo,t):
        r=t.get('religion')
        if r in ('christian',None,''): s.pow.append((k,i,la,lo,t))
        elif r: s.other.append((k,i,la,lo,r,t.get('name','')))
    def way(s,w):
        t=w.tags
        try:
            hw=t.get('highway')
            if hw and hw not in WALK_BAD and t.get('foot') not in ('no','private') and t.get('access') not in ('private','no') and t.get('area')!='yes':
                pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
                if any(inb(p[1],p[2]) for p in pts):
                    for (a,la1,lo1),(b,la2,lo2) in zip(pts,pts[1:]):
                        s.nodes[a]=(la1,lo1);s.nodes[b]=(la2,lo2)
                        s.edges.append((a,b,math.hypot((la1-la2)*111200,(lo1-lo2)*111320*math.cos(math.radians(la1)))))
            if t.get('railway') in ('rail','light_rail','subway','tram') and t.get('service') is None:
                c=[[round(n.location.lon,5),round(n.location.lat,5)] for n in w.nodes]
                if any(inb(p[1],p[0],0.05) for p in c): s.ways[w.id]=c
            if t.get('amenity')=='place_of_worship' or ('addr:housenumber' in t and 'addr:street' in t) or t.get('building') in ('apartments','residential','house'):
                cs=[(n.location.lat,n.location.lon) for n in w.nodes];la=sum(c[0] for c in cs)/len(cs);lo=sum(c[1] for c in cs)/len(cs)
                if not inb(la,lo,0.02): return
                tt={x.k:x.v for x in t}
                if tt.get('amenity')=='place_of_worship': s._pow('w',w.id,la,lo,tt)
                if 'addr:housenumber' in tt and 'addr:street' in tt: s.addr[(tt.get('addr:postcode',''),tt['addr:street'],tt['addr:housenumber'])]=(la,lo)
        except osmium.InvalidLocationError: pass
    def relation(s,r):
        t=r.tags
        if t.get('type')=='route' and t.get('route') in ('train','light_rail','subway','tram'):
            s.rels.append(({x.k:x.v for x in t},[m.ref for m in r.members if m.type=='w']))
    def area(s,a):
        t=a.tags
        try:
            if t.get('boundary') in ('administrative','postal_code') and not a.from_way():
                g=wkb.loads(wkbf.create_multipolygon(a),hex=True)
                c=g.representative_point()
                if inb(c.y,c.x,0.05) and (t.get('boundary')=='postal_code' or t.get('admin_level') in ('6','8','9','10')):
                    s.adm.append(({x.k:x.v for x in t},g.wkt))
            if t.get('amenity')=='place_of_worship' and not a.from_way():
                g=wkb.loads(wkbf.create_multipolygon(a),hex=True).representative_point()
                if inb(g.y,g.x,0.02): s._pow('r',a.orig_id(),g.y,g.x,{x.k:x.v for x in t})
        except Exception as e: pass
h=H();h.apply_file(F,locations=True,idx='flex_mem')
json.dump(h.pow,open(O+'osm_pow.json','w'),ensure_ascii=False)
json.dump(h.other,open(O+'osm_pow_other.json','w'),ensure_ascii=False)
json.dump(h.st,open(O+'osm_stations.json','w'),ensure_ascii=False)
json.dump([[k[0],k[1],k[2],v[0],v[1]] for k,v in h.addr.items()],open(O+'osm_addr.json','w'),ensure_ascii=False)
lines=[]
for t,ws in h.rels:
    sg=[h.ways[w] for w in ws if w in h.ways]
    if sg: lines.append({'name':t.get('name'),'ref':t.get('ref'),'colour':t.get('colour'),'route':t.get('route'),'network':t.get('network'),'segs':sg})
json.dump(lines,open(O+'osm_routes.json','w'),ensure_ascii=False)
json.dump(h.adm,open(O+'osm_admin.json','w'),ensure_ascii=False)
ids=list(h.nodes);idx={k:i for i,k in enumerate(ids)}
np.save(O+'net/nodes.npy',np.array([h.nodes[k] for k in ids]))
np.save(O+'net/edges.npy',np.array([(idx[a],idx[b],d) for a,b,d in h.edges]))
print('pow',len(h.pow),'other',len(h.other),'stations',len(h.st),'addr',len(h.addr),'routes',len(lines),'admin',len(h.adm),'net',len(ids),len(h.edges))
