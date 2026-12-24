# One pass over the Algeria OSM extract (download.openstreetmap.fr, Dec 2026), Algiers box:
# Christian places of worship / church buildings / former churches, and administrative boundaries.
import osmium,sys,json,re
W,S,E,N=-7.85,33.40,-7.30,33.75
RX=re.compile(r'[ée]glise|church|chapel|chapelle|basilique|cath[ée]drale|temple protestant|كنيسة|كاتدرائية|بازيليك|kirche',re.I)
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.c=[];s.r=[]
    def chk(s,o,lat,lon,typ):
        t={x.k:x.v for x in o.tags}
        if not (W<lon<E and S<lat<N): return
        nm=' '.join(v for k,v in t.items() if k.startswith('name'))
        if t.get('religion')=='christian' or t.get('building') in ('church','chapel','cathedral') or RX.search(nm) or t.get('historic')=='church' or 'church' in (t.get('disused:amenity','')+t.get('was:amenity','')):
            s.c.append(dict(id=typ+str(o.id),la=lat,lo=lon,t=t))
    def node(s,n):
        if n.tags: s.chk(n,n.location.lat,n.location.lon,'n')
    def area(s,a):
        t={x.k:x.v for x in a.tags}
        try:
            ring=[(p.lat,p.lon) for p in next(a.outer_rings())]
        except Exception: return
        la=sum(p[0] for p in ring)/len(ring);lo=sum(p[1] for p in ring)/len(ring)
        s.chk(a,la,lo,'w' if a.from_way() else 'r')
    def relation(s,r):
        t={x.k:x.v for x in r.tags}
        if t.get('boundary')=='administrative': s.r.append((r.id,t.get('admin_level'),t.get('name'),t.get('name:fr'),t.get('name:ar'),t.get('ref'),t.get('population')))
h=H();h.apply_file(sys.argv[1],locations=True)
json.dump(h.c,open('/tmp/cas/work/osm_ch.json','w'),ensure_ascii=False)
json.dump(h.r,open('/tmp/cas/work/rels.json','w'),ensure_ascii=False)
print(len(h.c),len(h.r))
