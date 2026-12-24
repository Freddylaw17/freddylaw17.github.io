# Walking network, rail, stations and schools from the Overpass tiles (maps.mail.ru) + BBBike Saigon extract.
import osmium,pickle,math,glob
FILES=sorted(glob.glob('/tmp/hcm/raw/tiles/*.osm'))+['/tmp/hcm/raw/saigon.pbf']
BAD={'motorway','motorway_link','trunk_link','construction','proposed','bus_guideway','raceway','platform','corridor','abandoned'}
SEEN=set();SR=set();SN=set()
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__();s.nodes={};s.edges={};s.railw={};s.rel=[];s.st=[];s.sch=[]
    def node(s,n):
        if not len(n.tags) or n.id in SN: return
        SN.add(n.id);t={x.k:x.v for x in n.tags}
        if t.get('railway') in('station','halt') or t.get('public_transport')=='station': s.st.append((n.location.lat,n.location.lon,t))
        if t.get('amenity') in('school','college','university'): s.sch.append(('n',n.id,n.location.lat,n.location.lon,t))
    def way(s,w):
        if w.id in SEEN: return
        try: cs=[(x.ref,x.lat,x.lon) for x in w.nodes]
        except osmium.InvalidLocationError: return
        if not cs: return
        SEEN.add(w.id);t=w.tags;h=t.get('highway')
        if h and h not in BAD and t.get('foot')!='no' and t.get('access') not in('private','no') and t.get('area')!='yes':
            for (a,la1,lo1),(b,la2,lo2) in zip(cs,cs[1:]):
                s.nodes[a]=(la1,lo1);s.nodes[b]=(la2,lo2)
                s.edges[(min(a,b),max(a,b))]=math.hypot((la1-la2)*110950,(lo1-lo2)*111320*math.cos(math.radians(la1)))
        if t.get('railway') in('rail','light_rail','subway','monorail') : s.railw[w.id]=([(la,lo) for _,la,lo in cs],{x.k:x.v for x in t})
        if t.get('amenity') in('school','college','university'):
            s.sch.append(('w',w.id,sum(c[1] for c in cs)/len(cs),sum(c[2] for c in cs)/len(cs),{x.k:x.v for x in t}))
    def relation(s,r):
        if r.id in SR: return
        t={x.k:x.v for x in r.tags}
        if t.get('type')=='route' and t.get('route') in('train','light_rail','subway','monorail'):
            SR.add(r.id);s.rel.append((r.id,t,[m.ref for m in r.members if m.type=='w']))
h=H()
for f in FILES:
    try: h.apply_file(f,locations=True,idx='flex_mem')
    except Exception as e: print('FAIL',f,e);continue
    print(f.split('/')[-1],len(h.nodes),len(h.edges),flush=True)
print('rail',len(h.railw),'rel',[(t.get('name'),t.get('route')) for _,t,_ in h.rel],'st',len(h.st),'sch',len(h.sch))
pickle.dump(dict(rel=h.rel,railw=h.railw,st=h.st,sch=h.sch),open('/tmp/hcm/work/osm.pkl','wb'))
pickle.dump((h.nodes,list((a,b,d) for (a,b),d in h.edges.items())),open('/tmp/hcm/work/walk.pkl','wb'))
