# One pass over the BBBike Bangkok extract plus OSM API tiles for the east and west edges (outside the BBBike box),
# clipped to the BMA box: Christian and other places of worship, rail, stations, schools, place names, walk network.
import osmium,math,pickle,sys,glob,collections
W,S,E_,N=100.31,13.48,100.96,13.97
def inb(la,lo): return la is not None and S<=la<=N and W<=lo<=E_
WALK_BAD={'motorway','motorway_link','trunk_link','construction','proposed','raceway','bus_guideway','corridor','platform','elevator','busway','abandoned','disused','razed'}
out={'pow':[],'railw':{},'rel':[],'st':[],'sch':[],'bchurch':[],'place':[],'otherpow':[]}
nodes={};edges={};seen=set()
def cen(cs): return sum(c[0] for c in cs)/len(cs),sum(c[1] for c in cs)/len(cs)
class H(osmium.SimpleHandler):
    def node(s,n):
        if not len(n.tags) or ('n',n.id) in seen: return
        la,lo=n.location.lat,n.location.lon
        if not inb(la,lo): return
        seen.add(('n',n.id))
        t={x.k:x.v for x in n.tags}; s.tagged(t,'n',n.id,la,lo)
        if t.get('place') in ('suburb','neighbourhood','quarter','village','locality','town','city','hamlet') and t.get('name'): out['place'].append((la,lo,t))
        if t.get('railway') in ('station','halt') or t.get('public_transport')=='station': out['st'].append((la,lo,t))
    def tagged(s,t,typ,i,la,lo):
        if t.get('amenity')=='place_of_worship':
            if t.get('religion')=='christian': out['pow'].append((typ,i,la,lo,t))
            else: out['otherpow'].append((typ,i,la,lo,t.get('religion',''),t.get('name','')))
        elif t.get('building') in ('church','chapel','cathedral') and t.get('amenity')!='place_of_worship': out['bchurch'].append((typ,i,la,lo,t))
        if t.get('amenity') in ('school','college','university','kindergarten'): out['sch'].append((typ,i,la,lo,t))
    def way(s,w):
        if ('w',w.id) in seen: return
        t={x.k:x.v for x in w.tags} if len(w.tags) else {}
        if not t: return
        try: cs=[(nd.lat,nd.lon) for nd in w.nodes]
        except Exception: return
        if not cs or not any(inb(*c) for c in cs[::max(1,len(cs)//4)]+[cs[-1]]): return
        seen.add(('w',w.id))
        if t.get('railway') in ('rail','subway','light_rail','monorail') and t.get('service') is None:
            out['railw'][w.id]=([(round(a,5),round(b,5)) for a,b in cs],t.get('railway'),t.get('usage',''),t.get('tunnel',''))
        hw=t.get('highway')
        if hw and hw not in WALK_BAD and t.get('foot')!='no' and t.get('access') not in ('private','no') and t.get('area')!='yes':
            ids=[nd.ref for nd in w.nodes]
            for k in range(len(ids)-1):
                a,b=ids[k],ids[k+1];(la1,lo1),(la2,lo2)=cs[k],cs[k+1]
                nodes[a]=(la1,lo1);nodes[b]=(la2,lo2)
                edges[(w.id,k)]=(a,b,math.hypot((la1-la2)*110950,(lo1-lo2)*107900))
        if w.is_closed() or t.get('amenity') or t.get('building'):
            la,lo=cen(cs)
            if inb(la,lo): s.tagged(t,'w',w.id,la,lo)
    def relation(s,r):
        if ('r',r.id) in seen: return
        seen.add(('r',r.id))
        t={x.k:x.v for x in r.tags}
        if t.get('route') in ('train','subway','light_rail','monorail'):
            out['rel'].append((r.id,t,[m.ref for m in r.members if m.type=='w']))
        if t.get('type')=='multipolygon' and t.get('amenity')=='place_of_worship' and t.get('religion')=='christian':
            out['pow'].append(('r',r.id,None,None,t))
for f in [sys.argv[1]]+sorted(glob.glob(sys.argv[2]+'/*.osm')):
    h=H(); h.apply_file(f,locations=True,idx='flex_mem'); print(f,len(out['pow']),len(edges))
print({k:len(v) for k,v in out.items()},'walk nodes',len(nodes),'edges',len(edges))
pickle.dump(out,open('/tmp/bkk/work/osm.pkl','wb'))
pickle.dump((nodes,list(edges.values())),open('/tmp/bkk/work/walk.pkl','wb'))
