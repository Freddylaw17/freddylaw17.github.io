# Street names, named buildings/places and postcode points from the OSM extract, for geocoding directory addresses.
import osmium,pickle,sys,collections
W,S,E_,N=101.22,2.62,101.92,3.42
def inb(la,lo): return S<=la<=N and W<=lo<=E_
streets=collections.defaultdict(list);pc=collections.defaultdict(list);names=collections.defaultdict(list)
class H(osmium.SimpleHandler):
    def node(s,n):
        if not len(n.tags): return
        la,lo=n.location.lat,n.location.lon
        if not inb(la,lo): return
        t=n.tags
        if 'addr:postcode' in t: pc[t['addr:postcode'].strip()].append((la,lo))
        if 'name' in t: names[t['name'].lower()].append((la,lo))
    def way(s,w):
        t=w.tags
        if not len(t): return
        try: cs=[(nd.lat,nd.lon) for nd in w.nodes]
        except Exception: return
        if not cs: return
        la=sum(c[0] for c in cs)/len(cs);lo=sum(c[1] for c in cs)/len(cs)
        if not inb(la,lo): return
        if 'highway' in t and 'name' in t: streets[t['name'].lower()].append((la,lo))
        else:
            if 'addr:postcode' in t: pc[t['addr:postcode'].strip()].append((la,lo))
            if 'name' in t: names[t['name'].lower()].append((la,lo))
H().apply_file(sys.argv[1],locations=True,idx='flex_mem')
print(len(streets),len(pc),len(names))
pickle.dump(dict(streets=dict(streets),pc=dict(pc),names=dict(names)),open('/tmp/kl/work/addr.pkl','wb'))
