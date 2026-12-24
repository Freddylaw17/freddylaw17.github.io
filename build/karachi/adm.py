# List OSM administrative boundaries (relations) in the Karachi box.
import osmium,sys,collections
W,S,E,N=66.6,24.6,67.6,25.65
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.r=[]
    def relation(s,r):
        t={x.k:x.v for x in r.tags}
        if t.get('boundary') in ('administrative','census') or t.get('place') in ('suburb','neighbourhood','quarter'):
            s.r.append((r.id,t.get('admin_level'),t.get('boundary'),t.get('name:en') or t.get('name'),t.get('place')))
h=H();h.apply_file(sys.argv[1])
print(len(h.r))
import pickle;pickle.dump(h.r,open('/tmp/kar/work/rels.pkl','wb'))
