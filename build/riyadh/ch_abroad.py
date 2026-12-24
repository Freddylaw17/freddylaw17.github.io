import osmium,sys
class H(osmium.SimpleHandler):
    def __init__(s,f):super().__init__();s.f=f
    def handle(s,o,la,lo):
        t=o.tags
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian' or t.get('building') in('church','cathedral','chapel'):
            print(s.f,o.id,round(la,5),round(lo,5),t.get('name'),'|',t.get('name:en'),'|',t.get('denomination'),'|',t.get('website'))
    def node(s,n):
        if n.location.valid():s.handle(n,n.location.lat,n.location.lon)
    def way(s,w):
        try: ps=[(n.lat,n.lon) for n in w.nodes]
        except Exception: return
        if ps: s.handle(w,sum(p[0] for p in ps)/len(ps),sum(p[1] for p in ps)/len(ps))
for f in sys.argv[1:]: H(f).apply_file(f,locations=True)
