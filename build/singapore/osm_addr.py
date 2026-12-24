import osmium,json,collections
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__(); s.a={}; s.streets=collections.defaultdict(list)
    def rec(s,t,la,lo):
        hn=t.get('addr:housenumber'); st=t.get('addr:street')
        if hn and st: s.a[(hn.upper()+'|'+st.upper())]=[la,lo]
    def node(s,n):
        if len(n.tags): s.rec({t.k:t.v for t in n.tags},n.location.lat,n.location.lon)
    def way(s,w):
        if not len(w.tags): return
        t={x.k:x.v for x in w.tags}
        try: cs=[(nd.lat,nd.lon) for nd in w.nodes]
        except Exception: return
        if not cs: return
        la=sum(c[0] for c in cs)/len(cs); lo=sum(c[1] for c in cs)/len(cs)
        s.rec(t,la,lo)
        if t.get('highway') and t.get('name'): s.streets[t['name'].upper()].append([la,lo])
h=H(); h.apply_file('osm/sg.osm.pbf',locations=True)
json.dump(h.a,open('osm/addr.json','w')); json.dump({k:v[len(v)//2] for k,v in h.streets.items()},open('osm/streets.json','w'))
print(len(h.a),len(h.streets))
