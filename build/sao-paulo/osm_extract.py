import osmium,pickle
BB=(-46.84,-24.02,-46.35,-23.35)
def inb(lo,la): return BB[0]<=lo<=BB[2] and BB[1]<=la<=BB[3]
WALK=set('footway path pedestrian steps living_street residential service unclassified tertiary tertiary_link secondary secondary_link primary primary_link trunk trunk_link track cycleway corridor road'.split())
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.pow=[];s.edges=[];s.nodes={}
    def tagd(s,o): return {t.k:t.v for t in o.tags}
    def node(s,n):
        if 'amenity' in n.tags and n.tags['amenity']=='place_of_worship' and n.location.valid() and inb(n.location.lon,n.location.lat):
            s.pow.append(('n',n.id,n.location.lat,n.location.lon,s.tagd(n)))
    def way(s,w):
        t=w.tags
        if t.get('amenity')=='place_of_worship' or (t.get('building') in ('church','cathedral','chapel') ):
            try:
                pts=[(nd.lat,nd.lon) for nd in w.nodes if nd.location.valid()]
                if pts:
                    la=sum(p[0] for p in pts)/len(pts);lo=sum(p[1] for p in pts)/len(pts)
                    if inb(lo,la): s.pow.append(('w',w.id,la,lo,s.tagd(w)))
            except Exception: pass
        hw=t.get('highway')
        if hw in WALK and t.get('access') not in ('private','no') and t.get('foot')!='no':
            prev=None
            for nd in w.nodes:
                if not nd.location.valid(): prev=None;continue
                lo,la=nd.location.lon,nd.location.lat
                if not inb(lo,la): prev=None;continue
                s.nodes[nd.ref]=(lo,la)
                if prev is not None: s.edges.append((prev,nd.ref))
                prev=nd.ref
h=H();h.apply_file('raw/spstate.osm.pbf',locations=True,idx='flex_mem')
pickle.dump(dict(pow=h.pow,edges=h.edges,nodes=h.nodes),open('work/osm.pkl','wb'))
print(len(h.pow),len(h.edges),len(h.nodes))
