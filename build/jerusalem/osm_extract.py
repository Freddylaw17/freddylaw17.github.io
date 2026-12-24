# One pass over the Egypt OSM extract, clipped to a Greater Cairo box: Christian places of worship, rail, stations, schools, place names, building grid.
# Christian places of worship, rail, stations, schools, place names, building area grid, walk network.
import osmium,json,math,pickle,sys,collections
W,S,E_,N=35.08,31.70,35.33,31.90
def inb(la,lo): return la is not None and S<=la<=N and W<=lo<=E_
WALK_BAD={'motorway','motorway_link','trunk_link','construction','proposed','raceway','bus_guideway','corridor','platform','elevator','busway','abandoned','disused','razed'}
out={'pow':[],'railw':{},'rel':[],'st':[],'sch':[],'bchurch':[],'place':[],'otherpow':[]}
G=collections.defaultdict(float)  # building footprint m2 per 0.0015 deg cell
nodes={};edges=[]
def cen(cs): return sum(c[0] for c in cs)/len(cs),sum(c[1] for c in cs)/len(cs)
def area(cs):
    a=0
    for k in range(len(cs)-1):
        (y1,x1),(y2,x2)=cs[k],cs[k+1];a+=x1*y2-x2*y1
    return abs(a)/2*110950*105200
class H(osmium.SimpleHandler):
    def node(s,n):
        if not len(n.tags): return
        la,lo=n.location.lat,n.location.lon
        if not inb(la,lo): return
        t={x.k:x.v for x in n.tags}; s.tagged(t,'n',n.id,la,lo)
        if t.get('place') in ('suburb','neighbourhood','quarter','village','locality','town','city') and t.get('name'): out['place'].append((la,lo,t))
        if t.get('railway') in ('station','halt') or t.get('public_transport')=='station': out['st'].append((la,lo,t))
    def tagged(s,t,typ,i,la,lo):
        if t.get('amenity')=='place_of_worship':
            if t.get('religion')=='christian': out['pow'].append((typ,i,la,lo,t))
            elif t.get('religion') in (None,'') and t.get('name'): out['pow'].append((typ,i,la,lo,t))
            else: out['otherpow'].append((typ,i,la,lo,t.get('religion','')))
        elif t.get('building') in ('church','chapel','cathedral') and t.get('amenity')!='place_of_worship': out['bchurch'].append((typ,i,la,lo,t))
        if t.get('amenity') in ('school','college','university'): out['sch'].append((typ,i,la,lo,t))
    def way(s,w):
        t={x.k:x.v for x in w.tags} if len(w.tags) else {}
        if not t: return
        try: cs=[(nd.lat,nd.lon) for nd in w.nodes]
        except Exception: return
        if not cs or not (inb(*cs[0]) or inb(*cs[-1])): return
        if t.get('railway') in ('rail','subway','light_rail','monorail','tram') and t.get('service') is None:
            out['railw'][w.id]=([(round(a,5),round(b,5)) for a,b in cs],t.get('railway'),t.get('usage',''),t.get('tunnel',''))
        hw=t.get('highway')
        if False and hw and hw not in WALK_BAD and t.get('foot')!='no' and t.get('access') not in ('private','no') and t.get('area')!='yes':
            ids=[nd.ref for nd in w.nodes]
            for k in range(len(ids)-1):
                a,b=ids[k],ids[k+1];(la1,lo1),(la2,lo2)=cs[k],cs[k+1]
                nodes[a]=(la1,lo1);nodes[b]=(la2,lo2)
                edges.append((a,b,math.hypot((la1-la2)*110950,(lo1-lo2)*105200)))
        if w.is_closed() or t.get('amenity') or t.get('building'):
            la,lo=cen(cs)
            if inb(la,lo):
                s.tagged(t,'w',w.id,la,lo)
                b=t.get('building')
                if b and w.is_closed() and b not in ('industrial','warehouse','commercial','office','retail','church','temple','mosque','school','hospital','train_station','roof','garage','shed','construction','government','university','college'):
                    lv=t.get('building:levels','')
                    try: lv=max(1,min(60,float(lv)))
                    except: lv=0
                    G[(int(la/0.0015),int(lo/0.0015))]+=area(cs)*(lv if lv else 1)
    def relation(s,r):
        t={x.k:x.v for x in r.tags}
        if t.get('route') in ('train','subway','light_rail','monorail','tram'):
            out['rel'].append((r.id,t,[m.ref for m in r.members if m.type=='w']))
        if t.get('type')=='multipolygon' and t.get('amenity')=='place_of_worship' and t.get('religion')=='christian':
            out['pow'].append(('r',r.id,None,None,t))
h=H(); h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
print({k:len(v) for k,v in out.items()},'walk nodes',len(nodes),'edges',len(edges),'grid cells',len(G))
out['grid']=dict(G)
pickle.dump(out,open('/tmp/jlm/work/osm.pkl','wb'))
pickle.dump((nodes,edges),open('/tmp/jlm/work/walk.pkl','wb'))
