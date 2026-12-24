# One pass over the Mexico City OSM extract: Christian and other places of worship, rail/cable lines, stations, walk network.
import osmium,pickle,math,collections,sys
out={'pow':[],'other':[],'lines':[],'rel':{},'st':[],'place':[]}
nodes={};edges=[]
WALK_BAD={'motorway','motorway_link','trunk_link','construction','proposed','raceway','bus_guideway','platform','elevator','busway','abandoned','disused','razed'}
IN=lambda la,lo: 22.92<la<23.19 and -82.56<lo<-82.07
def cen(cs): return sum(c[0] for c in cs)/len(cs),sum(c[1] for c in cs)/len(cs)
class H(osmium.SimpleHandler):
    def pw(s,t,typ,i,la,lo):
        if t.get('amenity')=='place_of_worship' or t.get('building') in('church','chapel','cathedral'):
            if t.get('religion')=='christian' or (t.get('amenity')!='place_of_worship' and not t.get('religion')): out['pow'].append((typ,i,la,lo,t))
            else: out['other'].append((typ,i,la,lo,t.get('religion','')))
    def node(s,n):
        if not len(n.tags): return
        t={x.k:x.v for x in n.tags}; la,lo=n.location.lat,n.location.lon
        if not IN(la,lo): return
        s.pw(t,'n',n.id,la,lo)
        if t.get('railway') in('station','halt') or t.get('aerialway')=='station' or (t.get('public_transport')=='station' and t.get('station') in('subway','light_rail','train')):
            out['st'].append((la,lo,t))
        if t.get('place') in('suburb','neighbourhood','quarter','village','town') and t.get('name'): out['place'].append((la,lo,t))
    def way(s,w):
        if not len(w.tags): return
        t={x.k:x.v for x in w.tags}
        try: cs=[(nd.lat,nd.lon) for nd in w.nodes]
        except Exception: return
        if not cs: return
        if not any(IN(a,b) for a,b in cs[::max(1,len(cs)//8)]+[cs[-1]]): return
        if (t.get('railway') in('rail','subway','light_rail','tram') and not t.get('service')) or t.get('aerialway') in('cable_car','gondola') or (t.get('highway')=='busway'):
            out['lines'].append((w.id,[(round(a,5),round(b,5)) for a,b in cs],t))
        hw=t.get('highway')
        if hw and hw not in WALK_BAD and t.get('foot')!='no' and t.get('access') not in('private','no') and t.get('area')!='yes':
            ids=[nd.ref for nd in w.nodes]
            for k in range(len(ids)-1):
                (la1,lo1),(la2,lo2)=cs[k],cs[k+1]; nodes[ids[k]]=(la1,lo1); nodes[ids[k+1]]=(la2,lo2)
                edges.append((ids[k],ids[k+1],math.hypot((la1-la2)*110780,(lo1-lo2)*104900)))
        if t.get('amenity')=='place_of_worship' or t.get('building') in('church','chapel','cathedral'):
            la,lo=cen(cs); s.pw(t,'w',w.id,la,lo)
    def relation(s,r):
        t={x.k:x.v for x in r.tags}
        if t.get('route') in('subway','light_rail','train','aerialway','bus','trolleybus','tram'):
            out['rel'][r.id]=(t,[m.ref for m in r.members if m.type=='w'])
        if t.get('type')=='multipolygon' and t.get('amenity')=='place_of_worship':
            out['pow'].append(('r',r.id,None,None,t)) if t.get('religion')=='christian' else None
h=H(); h.apply_file(sys.argv[1],locations=True,idx='flex_mem')
print({k:len(v) for k,v in out.items()},'walk',len(nodes),len(edges))
pickle.dump(out,open('/tmp/hv/work/osm.pkl','wb')); pickle.dump((nodes,edges),open('/tmp/hv/work/walk.pkl','wb'))
