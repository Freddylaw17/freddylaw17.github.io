# OSM schools and colleges in the Johannesburg box, with religion/denomination tags and names (for the schools layer).
import osmium,json,collections
BX=(27.69,-26.55,28.24,-25.88)
def inb(la,lo): return BX[0]<=lo<=BX[2] and BX[1]<=la<=BX[3]
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.o=[]
    def _a(s,la,lo,t):
        if inb(la,lo) and t.get('amenity') in('school','college','university'): s.o.append((round(la,5),round(lo,5),{k:t[k] for k in ('name','amenity','religion','denomination','operator','isced:level','school','operator:type') if k in t}))
    def node(s,n):
        if 'amenity' in n.tags: s._a(n.location.lat,n.location.lon,{x.k:x.v for x in n.tags})
    def way(s,w):
        if 'amenity' in w.tags:
            try:
                cs=[(n.location.lat,n.location.lon) for n in w.nodes];s._a(sum(c[0] for c in cs)/len(cs),sum(c[1] for c in cs)/len(cs),{x.k:x.v for x in w.tags})
            except osmium.InvalidLocationError: pass
h=H();h.apply_file('/tmp/jhb/raw/gauteng.osm.pbf',locations=True,idx='flex_mem')
json.dump(h.o,open('/tmp/jhb/osm_schools.json','w'),ensure_ascii=False)
print(len(h.o),collections.Counter((t.get('amenity'),t.get('denomination') or t.get('religion')) for _,_,t in h.o).most_common(15))
