# From the Metro Manila OSM extract: Christian places of worship, walk network, rail lines/stations, schools.
import osmium,pickle,math
from shapely.geometry import Polygon
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__();s.pow=[];s.nodes={};s.edges=[];s.railw={};s.rel=[];s.st=[];s.sch=[]
    def tagd(s,o): return {t.k:t.v for t in o.tags}
    def node(s,n):
        t=s.tagd(n)
        if t.get('amenity')=='place_of_worship' or t.get('building') in('church','chapel','cathedral'): s.pow.append(('n',n.id,n.location.lat,n.location.lon,t))
        if t.get('railway') in('station','halt') or t.get('public_transport')=='station': s.st.append((n.location.lat,n.location.lon,t))
        if t.get('amenity') in('school','college','university'): s.sch.append(('n',n.id,n.location.lat,n.location.lon,t))
    def way(s,w):
        t=s.tagd(w)
        try: cs=[(x.lat,x.lon) for x in w.nodes]
        except osmium.InvalidLocationError: return
        if not cs: return
        cy=sum(c[0] for c in cs)/len(cs);cx=sum(c[1] for c in cs)/len(cs)
        if t.get('amenity')=='place_of_worship' or t.get('building') in('church','chapel','cathedral'): s.pow.append(('w',w.id,cy,cx,t))
        if t.get('amenity') in('school','college','university'): s.sch.append(('w',w.id,cy,cx,t))
        h=t.get('highway')
        if h and h not in('motorway','motorway_link','trunk_link','construction','proposed','bus_guideway','raceway') and t.get('foot')!='no' and t.get('access') not in('private','no'):
            ids=[x.ref for x in w.nodes]
            for (a,ca),(b,cb) in zip(zip(ids,cs),zip(ids[1:],cs[1:])):
                s.nodes[a]=ca;s.nodes[b]=cb
                d=math.hypot((ca[0]-cb[0])*110950,(ca[1]-cb[1])*110600*0.97);s.edges.append((a,b,d))
        if t.get('railway') in('rail','light_rail','subway','monorail','narrow_gauge'): s.railw[w.id]=(cs,t)
    def relation(s,r):
        t=s.tagd(r)
        if t.get('type')=='route' and t.get('route') in('train','light_rail','subway','monorail'):
            s.rel.append((r.id,t,[m.ref for m in r.members if m.type=='w']))
h=H();h.apply_file('/tmp/mn/raw/ncr.pbf',locations=True)
print('pow',len(h.pow),'nodes',len(h.nodes),'edges',len(h.edges),'rail',len(h.railw),'rel',len(h.rel),'st',len(h.st),'sch',len(h.sch))
pickle.dump(dict(pow=h.pow,rel=h.rel,railw=h.railw,st=h.st,sch=h.sch),open('/tmp/mn/work/osm.pkl','wb'))
pickle.dump((h.nodes,h.edges),open('/tmp/mn/work/walk.pkl','wb'))
