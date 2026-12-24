# One pass over the four OSM extracts: Christian places of worship, walk network, buildings, rail/tram, Lake Geneva
import osmium,json,math,sys,numpy as np,pickle
from shapely.geometry import Polygon
from shapely import wkb
B=(5.68,45.90,6.57,46.56)
inb=lambda la,lo:B[1]<=la<=B[3] and B[0]<=lo<=B[2]
WALK_BAD={'motorway','motorway_link','trunk_link','construction','proposed','raceway','bus_guideway','corridor','abandoned','platform'}
RES={'apartments','residential','house','terrace','detached','semidetached_house','bungalow','farm','yes','dormitory'}
fab=osmium.geom.WKBFactory()
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__(); s.nodes={};s.edges=[];s.bld=[];s.pow=[];s.st=[];s.rail=[];s.lake=[];s.seen=set()
    def tg(s,o): return {t.k:t.v for t in o.tags}
    def node(s,n):
        if not len(n.tags): return
        t=s.tg(n)
        if not inb(n.location.lat,n.location.lon): return
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian': s.pow.append(('n',n.id,n.location.lat,n.location.lon,t))
        if t.get('railway') in ('station','halt','tram_stop') or (t.get('public_transport')=='station'):
            s.st.append((n.location.lat,n.location.lon,t.get('name',''),t.get('railway',''),t.get('station',''),t.get('operator','')))
    def way(s,w):
        t=s.tg(w) if len(w.tags) else {}
        if not t: return
        try:
            hw=t.get('highway')
            if hw and hw not in WALK_BAD and t.get('foot')!='no' and t.get('access') not in ('private','no') and t.get('area')!='yes':
                pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
                if not any(inb(p[1],p[2]) for p in pts): return
                for (a,la1,lo1),(b,la2,lo2) in zip(pts,pts[1:]):
                    s.nodes[a]=(la1,lo1);s.nodes[b]=(la2,lo2)
                    s.edges.append((a,b,math.hypot((la1-la2)*111132,(lo1-lo2)*111320*math.cos(math.radians(46.2)))))
                return
            rw=t.get('railway')
            if rw in ('rail','tram','light_rail') and t.get('service') is None and t.get('usage') in (None,'main','branch'):
                cs=[[round(n.location.lon,5),round(n.location.lat,5)] for n in w.nodes]
                if any(inb(c[1],c[0]) for c in cs): s.rail.append((rw,t.get('name',''),cs))
            b=t.get('building')
            if b and w.is_closed() and len(w.nodes)>=4:
                pts=[(n.location.lon,n.location.lat) for n in w.nodes]
                if not inb(pts[0][1],pts[0][0]): return
                if b in RES:
                    p=Polygon(pts); a=p.area*111132*111320*math.cos(math.radians(46.2))
                    if a<40: return
                    lv=t.get('building:levels','')
                    try: lv=float(lv)
                    except: lv=None
                    c=p.representative_point()
                    s.bld.append((round(c.y,6),round(c.x,6),round(a),lv,b))
        except osmium.InvalidLocationError: pass
    def area(s,a):
        t=s.tg(a)
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian':
            try:
                g=wkb.loads(fab.create_multipolygon(a),hex=True); c=g.representative_point()
                if inb(c.y,c.x): s.pow.append(('w' if a.from_way() else 'r',a.orig_id(),c.y,c.x,t))
            except Exception: pass
        if t.get('natural')=='water' and (t.get('name','').startswith('Lac Léman') or t.get('name','') in ('Lac Léman','Léman','Lac Léman - Lac de Genève','Lac de Genève') or t.get('wikidata')=='Q6403'):
            try: s.lake.append(wkb.loads(fab.create_multipolygon(a),hex=True))
            except Exception as e: print('lake err',e)
h=H()
for f in ['geneva','vaud','ain','haute_savoie']:
    h.apply_file('/tmp/gva/osm/%s.osm.pbf'%f,locations=True,idx='flex_mem')
    print(f,len(h.pow),len(h.edges),len(h.bld),len(h.lake),flush=True)
# dedupe pow (same object in two extracts)
seen=set();pw=[]
for p in h.pow:
    if (p[0],p[1]) in seen: continue
    seen.add((p[0],p[1])); pw.append(p)
json.dump(pw,open('/tmp/gva/raw/pow.json','w'),ensure_ascii=False)
ids=list(h.nodes); idx={k:i for i,k in enumerate(ids)}
ed=set()
E=[]
for a,b,d in h.edges:
    k=(min(a,b),max(a,b))
    if k in ed: continue
    ed.add(k); E.append((idx[a],idx[b],d))
np.save('/tmp/gva/raw/nodes.npy',np.array([h.nodes[k] for k in ids])); np.save('/tmp/gva/raw/edges.npy',np.array(E))
json.dump(list(set(h.bld)),open('/tmp/gva/raw/bld.json','w'))
json.dump(h.st,open('/tmp/gva/raw/stations.json','w'),ensure_ascii=False)
json.dump(h.rail,open('/tmp/gva/raw/rail.json','w'),ensure_ascii=False)
from shapely.ops import unary_union
pickle.dump(unary_union(h.lake) if h.lake else None,open('/tmp/gva/raw/lake.pkl','wb'))
print('pow',len(pw),'nodes',len(ids),'edges',len(E),'bld',len(h.bld),'st',len(h.st),'rail',len(h.rail))
