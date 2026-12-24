# Add OSM API tiles (fringes outside the BBBike Bogota extract) to the OSM pickle and walk graph.
import osmium,glob,pickle,math,sys
sys.path.insert(0,'/tmp/li/build')
out=pickle.load(open('/tmp/li/work/osm.pkl','rb')); nodes,edges=pickle.load(open('/tmp/li/work/walk.pkl','rb'))
seen={(p[0],p[1]) for p in out['pow']}; seenw=set()
WALK_BAD={'motorway','motorway_link','trunk_link','construction','proposed','raceway','bus_guideway','platform','elevator','busway','abandoned','disused','razed'}
class H(osmium.SimpleHandler):
    def node(s,n):
        t={x.k:x.v for x in n.tags}
        if t.get('amenity')=='place_of_worship' and ('n',n.id) not in seen:
            seen.add(('n',n.id)); (out['pow'] if t.get('religion')=='christian' else out['other']).append(('n',n.id,n.location.lat,n.location.lon,t) if t.get('religion')=='christian' else ('n',n.id,n.location.lat,n.location.lon,t.get('religion','')))
    def way(s,w):
        if w.id in seenw: return
        t={x.k:x.v for x in w.tags}
        try: cs=[(nd.lat,nd.lon) for nd in w.nodes]
        except Exception: return
        if not cs: return
        seenw.add(w.id)
        hw=t.get('highway')
        if hw and hw not in WALK_BAD and t.get('foot')!='no' and t.get('access') not in('private','no') and t.get('area')!='yes':
            ids=[nd.ref for nd in w.nodes]
            for k in range(len(ids)-1):
                (la1,lo1),(la2,lo2)=cs[k],cs[k+1]; nodes[ids[k]]=(la1,lo1); nodes[ids[k+1]]=(la2,lo2)
                edges.append((ids[k],ids[k+1],math.hypot((la1-la2)*110780,(lo1-lo2)*104900)))
        if (t.get('amenity')=='place_of_worship' or t.get('building') in('church','chapel','cathedral')) and ('w',w.id) not in seen:
            seen.add(('w',w.id)); la=sum(c[0] for c in cs)/len(cs); lo=sum(c[1] for c in cs)/len(cs)
            if t.get('religion')=='christian' or (t.get('amenity')!='place_of_worship' and not t.get('religion')): out['pow'].append(('w',w.id,la,lo,t))
n0=len(out['pow']);e0=len(edges)
for f in sorted(glob.glob('/tmp/li/raw/api/*.osm')):
    try: H().apply_file(f,locations=True)
    except Exception as ex: print('skip',f,ex)
print('pow +',len(out['pow'])-n0,'edges +',len(edges)-e0)
pickle.dump(out,open('/tmp/li/work/osm.pkl','wb')); pickle.dump((nodes,edges),open('/tmp/li/work/walk.pkl','wb'))
