# Points carrying addr:postcode inside the Greater Mumbai box, for postcode-area centres.
import osmium,pickle,sys,collections
W,S,E_,N=72.76,18.87,73.02,19.31
P=collections.defaultdict(list)
class H(osmium.SimpleHandler):
    def node(s,n):
        z=n.tags.get('addr:postcode') or n.tags.get('postal_code')
        if z and S<=n.location.lat<=N and W<=n.location.lon<=E_: P[z.replace(' ','')].append((n.location.lat,n.location.lon))
    def way(s,w):
        z=w.tags.get('addr:postcode') or w.tags.get('postal_code')
        if not z: return
        try: la=w.nodes[0].lat;lo=w.nodes[0].lon
        except Exception: return
        if S<=la<=N and W<=lo<=E_: P[z.replace(' ','')].append((la,lo))
H().apply_file(sys.argv[1],locations=True,idx='flex_mem')
pickle.dump(dict(P),open('/tmp/mum/work/pin.pkl','wb'));print(len(P),sum(len(v) for v in P.values()))
