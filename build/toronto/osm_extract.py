# One pass over the NSW OSM extract, clipped to the Greater Sydney box:
# Christian places of worship, address points, rail, stations, schools, walk network.
import osmium,json,math,pickle,sys
W,S,E_,N=-79.70,43.55,-79.05,43.90
def inb(la,lo): return S<=la<=N and W<=lo<=E_
WALK_BAD={'motorway','motorway_link','trunk_link','construction','proposed','raceway','bus_guideway','corridor','platform','elevator','busway','abandoned','disused','razed'}
out={'bld':[],'resi':[],'pow':[],'addr':[],'railw':{},'rel':[],'st':[],'sch':[],'bchurch':[]}
nodes={};edges=[]
def cen(cs):
    return sum(c[0] for c in cs)/len(cs),sum(c[1] for c in cs)/len(cs)
class H(osmium.SimpleHandler):
    def node(s,n):
        if not len(n.tags): return
        la,lo=n.location.lat,n.location.lon
        if not inb(la,lo): return
        t={x.k:x.v for x in n.tags}; s.tagged(t,'n',n.id,la,lo)
    def tagged(s,t,typ,i,la,lo):
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian': out['pow'].append((typ,i,la,lo,t))
        elif t.get('building') in ('church','chapel','cathedral') and t.get('name') and t.get('amenity')!='place_of_worship': out['bchurch'].append((typ,i,la,lo,t))
        if 'addr:housenumber' in t and 'addr:street' in t:
            out['addr'].append((t['addr:housenumber'],t['addr:street'],t.get('addr:suburb') or t.get('addr:city',''),t.get('addr:postcode',''),la,lo,t.get('amenity',''),t.get('building',''),t.get('name','')))
        if t.get('railway') in ('station','halt') and typ=='n': out['st'].append((la,lo,t))
        if t.get('amenity') in ('school','college','university') or t.get('building')=='school': out['sch'].append((typ,i,la,lo,t))
    def way(s,w):
        t={x.k:x.v for x in w.tags} if len(w.tags) else {}
        if not t: return
        try: cs=[(nd.lat,nd.lon) for nd in w.nodes]
        except Exception: return
        if not cs or not any(inb(*c) for c in cs[:1]+cs[-1:]): return
        if t.get('railway') in ('rail','subway','light_rail') and t.get('service') is None:
            out['railw'][w.id]=([(round(a,5),round(b,5)) for a,b in cs],t.get('railway'),t.get('usage',''),t.get('tunnel',''))
        hw=t.get('highway')
        if hw and hw not in WALK_BAD and t.get('foot')!='no' and t.get('access') not in ('private','no') and t.get('area')!='yes':
            ids=[nd.ref for nd in w.nodes]
            for k in range(len(ids)-1):
                a,b=ids[k],ids[k+1];(la1,lo1),(la2,lo2)=cs[k],cs[k+1]
                nodes[a]=(la1,lo1);nodes[b]=(la2,lo2)
                edges.append((a,b,math.hypot((la1-la2)*110950,(lo1-lo2)*92300)))
        if t.get('building') and w.is_closed() and len(cs)>3:
            la,lo=cen(cs)
            if inb(la,lo):
                a=0
                for k in range(len(cs)-1): a+=(cs[k][1]*110950*0.7230)*(cs[k+1][0]*110950)-(cs[k+1][1]*110950*0.7230)*(cs[k][0]*110950)
                lv=t.get('building:levels','')
                out['bld'].append((round(la,6),round(lo,6),round(abs(a)/2),t.get('building'),lv))
        if t.get('landuse')=='residential' and w.is_closed():
            out['resi'].append([(round(a,5),round(b,5)) for a,b in cs])
        if w.is_closed() or t.get('amenity') or t.get('building'):
            la,lo=cen(cs)
            if inb(la,lo): s.tagged(t,'w',w.id,la,lo)
    def relation(s,r):
        t={x.k:x.v for x in r.tags}
        if t.get('route') in ('train','subway','light_rail','tram'):
            out['rel'].append((r.id,t,[m.ref for m in r.members if m.type=='w']))
        if t.get('type')=='multipolygon' and t.get('amenity')=='place_of_worship' and t.get('religion')=='christian':
            out['pow'].append(('r',r.id,None,None,t))
h=H(); h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
print({k:len(v) for k,v in out.items()},'walk nodes',len(nodes),'edges',len(edges))
pickle.dump(out,open('/tmp/tor/work/osm.pkl','wb'))
pickle.dump((nodes,edges),open('/tmp/tor/work/walk.pkl','wb'))
