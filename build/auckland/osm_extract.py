# one pass over the Auckland OpenStreetMap data: BBBike "Auckland" extract (city core, 19 Dec 2026) plus six Overpass tiles
# (maps.mail.ru) for the rest of the Auckland Region. Christian places of worship, rail and ferry, addresses, residential buildings, walking network.
import osmium,json,math,numpy as np,glob
from shapely import wkb
FILES=['/tmp/akl/raw/akl_bbbike.pbf']+sorted(glob.glob('/tmp/akl/ov/*.osm'));O='/tmp/akl/'
WALK_BAD={'motorway','motorway_link','trunk','trunk_link','construction','proposed','raceway','bus_guideway','corridor','platform','abandoned','razed','bridleway'}
wkbf=osmium.geom.WKBFactory()
SEEN={'n':set(),'w':set(),'r':set()}
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__();s.pow=[];s.st=[];s.addr={};s.ways={};s.rels=[];s.nodes={};s.edges={};s.other=[];s.bld=[];s.sch=[]
    def node(s,n):
        if not len(n.tags) or n.id in SEEN['n']: return
        SEEN['n'].add(n.id)
        t={x.k:x.v for x in n.tags}
        if t.get('amenity')=='place_of_worship': s._pow('n',n.id,n.location.lat,n.location.lon,t)
        if t.get('amenity') in('school','college','university'): s.sch.append((n.location.lat,n.location.lon,t))
        if 'addr:housenumber' in t and 'addr:street' in t: s.addr[(t.get('addr:postcode',''),t['addr:street'],t['addr:housenumber'])]=(n.location.lat,n.location.lon)
        if t.get('railway') in ('station','halt') or t.get('amenity')=='ferry_terminal':
            s.st.append((round(n.location.lat,6),round(n.location.lon,6),t.get('name',''),t.get('railway') or 'ferry',t.get('station',''),t.get('network',''),t.get('operator','')))
    def _pow(s,k,i,la,lo,t):
        r=t.get('religion')
        if r in ('christian',None,''): s.pow.append((k,i,la,lo,t))
        elif r: s.other.append((k,i,la,lo,r,t.get('name','')))
    def way(s,w):
        if w.id in SEEN['w']: return
        t=w.tags
        try:
            pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
        except osmium.InvalidLocationError: return
        SEEN['w'].add(w.id)
        hw=t.get('highway')
        if hw and hw not in WALK_BAD and t.get('foot') not in ('no','private') and t.get('access') not in ('private','no') and t.get('area')!='yes':
            for (a,la1,lo1),(b,la2,lo2) in zip(pts,pts[1:]):
                s.nodes[a]=(la1,lo1);s.nodes[b]=(la2,lo2)
                s.edges[(min(a,b),max(a,b))]=math.hypot((la1-la2)*111200,(lo1-lo2)*111320*math.cos(math.radians(la1)))
        if t.get('railway') in ('rail','light_rail','subway','tram') and t.get('service') is None:
            s.ways[w.id]=[[round(lo,5),round(la,5)] for _,la,lo in pts]
        if t.get('route')=='ferry': s.ways[w.id]=[[round(lo,5),round(la,5)] for _,la,lo in pts]
        b=t.get('building')
        if b in ('residential','apartments','house','detached','semidetached_house','terrace','yes','dormitory','bungalow') and w.is_closed() and len(pts)>3:
            cs=[(la,lo) for _,la,lo in pts];kx=111320*math.cos(math.radians(cs[0][0]))
            xs=[c[1]*kx for c in cs];ys=[c[0]*111200 for c in cs]
            ar=abs(sum(xs[i]*ys[i+1]-xs[i+1]*ys[i] for i in range(len(cs)-1)))/2
            try: lv=float((t.get('building:levels') or '0').split(';')[0])
            except: lv=0
            if ar>=30: s.bld.append((round(sum(c[0] for c in cs)/len(cs),6),round(sum(c[1] for c in cs)/len(cs),6),round(ar),lv,b))
        tt=None
        if t.get('amenity') in('place_of_worship','school','college','university') or ('addr:housenumber' in t and 'addr:street' in t) or t.get('amenity')=='ferry_terminal' or t.get('railway')=='station':
            tt={x.k:x.v for x in t};la=sum(p[1] for p in pts)/len(pts);lo=sum(p[2] for p in pts)/len(pts)
            if tt.get('amenity')=='place_of_worship': s._pow('w',w.id,la,lo,tt)
            if tt.get('amenity') in('school','college','university'): s.sch.append((la,lo,tt))
            if tt.get('amenity')=='ferry_terminal' or tt.get('railway')=='station': s.st.append((round(la,6),round(lo,6),tt.get('name',''),tt.get('railway') or 'ferry','','',''))
            if 'addr:housenumber' in tt and 'addr:street' in tt: s.addr[(tt.get('addr:postcode',''),tt['addr:street'],tt['addr:housenumber'])]=(la,lo)
    def relation(s,r):
        if r.id in SEEN['r']: return
        SEEN['r'].add(r.id)
        t=r.tags
        if t.get('type')=='route' and t.get('route') in ('train','light_rail','subway','tram','ferry'):
            s.rels.append(({x.k:x.v for x in t},[m.ref for m in r.members if m.type=='w']))
    def area(s,a):
        t=a.tags
        try:
            if t.get('amenity')=='place_of_worship' and not a.from_way():
                g=wkb.loads(wkbf.create_multipolygon(a),hex=True).representative_point();s._pow('r',a.orig_id(),g.y,g.x,{x.k:x.v for x in t})
        except Exception: pass
h=H()
for f in FILES:
    SEEN['r']=set()  # relations: keep first, but area() needs per-file assembly
    h.apply_file(f,locations=True,idx='flex_mem');print(f,len(h.pow),len(h.edges),flush=True)
# de-duplicate places of worship by (type,id)
P={};[P.setdefault((k,i),(k,i,la,lo,t)) for k,i,la,lo,t in h.pow];pw=list(P.values())
json.dump(h.bld,open(O+'osm_bld.json','w'))
json.dump(pw,open(O+'osm_pow.json','w'),ensure_ascii=False)
json.dump(h.other,open(O+'osm_pow_other.json','w'),ensure_ascii=False)
json.dump(h.st,open(O+'osm_stations.json','w'),ensure_ascii=False)
json.dump([[la,lo,t] for la,lo,t in h.sch],open(O+'osm_schools.json','w'),ensure_ascii=False)
json.dump([[k[0],k[1],k[2],v[0],v[1]] for k,v in h.addr.items()],open(O+'osm_addr.json','w'),ensure_ascii=False)
seen=set();lines=[]
for t,ws in h.rels:
    key=(t.get('name'),t.get('ref'))
    if key in seen: continue
    seen.add(key);lines.append({'name':t.get('name'),'ref':t.get('ref'),'colour':t.get('colour'),'route':t.get('route'),'network':t.get('network'),'segs':[h.ways[w] for w in ws if w in h.ways]})
json.dump(lines,open(O+'osm_routes.json','w'),ensure_ascii=False)
ids=list(h.nodes);idx={k:i for i,k in enumerate(ids)}
np.save(O+'net/nodes.npy',np.array([h.nodes[k] for k in ids]))
np.save(O+'net/edges.npy',np.array([(idx[a],idx[b],d) for (a,b),d in h.edges.items()]))
print('pow',len(pw),'other',len(h.other),'stations',len(h.st),'addr',len(h.addr),'routes',len(lines),'bld',len(h.bld),'net',len(ids),len(h.edges))
