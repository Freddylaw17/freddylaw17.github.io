# One pass over the Niger OSM extract (download.openstreetmap.fr, Dec 2026), Niamey box:
# Christian places of worship / church buildings, admin boundaries and place nodes.
import osmium,sys,json,re
W,S,E,N=1.85,13.30,2.40,13.75
RX=re.compile(r'[ée]glise|church|chapel|chapelle|basilique|cath[ée]drale|temple|paroisse|assembl[ée]e',re.I)
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.c=[];s.r=[];s.pl=[]
    def chk(s,o,lat,lon,typ):
        t={x.k:x.v for x in o.tags}
        if not (W<lon<E and S<lat<N): return
        if t.get('place') in ('suburb','neighbourhood','quarter','village','hamlet','town','city'): s.pl.append(dict(id=typ+str(o.id),la=lat,lo=lon,t=t))
        nm=' '.join(v for k,v in t.items() if k.startswith('name'))
        if t.get('religion')=='christian' or t.get('building') in ('church','chapel','cathedral') or RX.search(nm) or t.get('historic')=='church':
            s.c.append(dict(id=typ+str(o.id),la=lat,lo=lon,t=t))
    def node(s,n):
        if n.tags: s.chk(n,n.location.lat,n.location.lon,'n')
    def area(s,a):
        try: ring=[(p.lat,p.lon) for p in next(a.outer_rings())]
        except Exception: return
        la=sum(p[0] for p in ring)/len(ring);lo=sum(p[1] for p in ring)/len(ring)
        s.chk(a,la,lo,'w' if a.from_way() else 'r')
    def relation(s,r):
        t={x.k:x.v for x in r.tags}
        if t.get('boundary')=='administrative': s.r.append((r.id,t.get('admin_level'),t.get('name'),t.get('name:fr'),t.get('ref'),t.get('population'),t.get('is_in')))
h=H();h.apply_file(sys.argv[1],locations=True)
json.dump(h.c,open('/tmp/nia/work/osm_ch.json','w'),ensure_ascii=False)
json.dump(h.r,open('/tmp/nia/work/rels.json','w'),ensure_ascii=False)
json.dump(h.pl,open('/tmp/nia/work/places.json','w'),ensure_ascii=False)
print(len(h.c),len(h.r),len(h.pl))
