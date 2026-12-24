# Copenhagen: BBBike Copenhagen extract (12.25-12.70 E) plus Overpass strips for western Høje-Taastrup; one pass over each file: Christian places of worship, rail stations and lines, city-district boundaries,
# addresses (for placing directory churches), walking network
import osmium,json,math,numpy as np,collections,re
from shapely import wkb
FS=['/tmp/cp/raw/cph.osm.pbf']+['/tmp/cp/raw/strip_%s.osm'%k for k in ('hw1','hw2','hw3','hw4','building','pow')];O='/tmp/cp/'
WALK_BAD={'motorway','motorway_link','trunk','trunk_link','construction','proposed','raceway','bus_guideway','corridor','platform','abandoned','razed','bridleway'}
wkbf=osmium.geom.WKBFactory()
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__();s.pow=[];s.st=[];s.addr={};s.ways={};s.rels=[];s.adm=[];s.nodes={};s.edges=[];s.other=[];s.bld=[]
    def node(s,n):
        if not len(n.tags): return
        t={x.k:x.v for x in n.tags}
        if t.get('amenity')=='place_of_worship': s._pow('n',n.id,n.location.lat,n.location.lon,t)
        if 'addr:housenumber' in t and 'addr:street' in t: s.addr[(t.get('addr:postcode',''),t['addr:street'],t['addr:housenumber'])]=(n.location.lat,n.location.lon)
        if t.get('railway') in ('station','halt') or (t.get('railway')=='tram_stop'):
            s.st.append((round(n.location.lat,6),round(n.location.lon,6),t.get('name',''),t.get('railway'),t.get('station',''),t.get('network',''),t.get('operator','')))
    def _pow(s,k,i,la,lo,t):
        r=t.get('religion')
        if r in ('christian',None,''):
            s.pow.append((k,i,la,lo,t))
        elif r: s.other.append((k,i,la,lo,r,t.get('name','')))
    def way(s,w):
        t=w.tags
        try:
            hw=t.get('highway')
            if hw and hw not in WALK_BAD and t.get('foot') not in ('no','private') and t.get('access') not in ('private','no') and t.get('area')!='yes':
                pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
                for (a,la1,lo1),(b,la2,lo2) in zip(pts,pts[1:]):
                    s.nodes[a]=(la1,lo1);s.nodes[b]=(la2,lo2)
                    s.edges.append((a,b,math.hypot((la1-la2)*111200,(lo1-lo2)*111320*math.cos(math.radians(la1)))))
            if t.get('railway') in ('rail','light_rail','subway','tram') and t.get('service') is None:
                s.ways[w.id]=[[round(n.location.lon,5),round(n.location.lat,5)] for n in w.nodes]
            b=t.get('building')
            if b in ('residential','apartments','house','detached','semidetached_house','terrace','yes','dormitory','bungalow') and w.is_closed():
                cs=[(n.location.lat,n.location.lon) for n in w.nodes]
                la0=cs[0][0];kx=111320*math.cos(math.radians(la0))
                xs=[c[1]*kx for c in cs];ys=[c[0]*111200 for c in cs]
                ar=abs(sum(xs[i]*ys[i+1]-xs[i+1]*ys[i] for i in range(len(cs)-1)))/2
                try: lv=float((t.get('building:levels') or '0').split(';')[0])
                except: lv=0
                if ar>=30: s.bld.append((round(sum(c[0] for c in cs)/len(cs),6),round(sum(c[1] for c in cs)/len(cs),6),round(ar),lv,b))
            if t.get('amenity')=='place_of_worship' or ('addr:housenumber' in t and 'addr:street' in t):
                cs=[(n.location.lat,n.location.lon) for n in w.nodes];la=sum(c[0] for c in cs)/len(cs);lo=sum(c[1] for c in cs)/len(cs)
                tt={x.k:x.v for x in t}
                if tt.get('amenity')=='place_of_worship': s._pow('w',w.id,la,lo,tt)
                if 'addr:housenumber' in tt and 'addr:street' in tt: s.addr[(tt.get('addr:postcode',''),tt['addr:street'],tt['addr:housenumber'])]=(la,lo)
        except osmium.InvalidLocationError: pass
    def relation(s,r):
        t=r.tags
        if t.get('type')=='route' and t.get('route') in ('train','light_rail','subway','tram'):
            s.rels.append(({x.k:x.v for x in t},[m.ref for m in r.members if m.type=='w']))
    def area(s,a):
        t=a.tags
        try:
            if t.get('boundary')=='administrative' and t.get('admin_level') in ('6','8','9','10','11') and not a.from_way():
                s.adm.append(({x.k:x.v for x in t},wkbf.create_multipolygon(a)))
            if t.get('amenity')=='place_of_worship' and not a.from_way():
                g=wkb.loads(wkbf.create_multipolygon(a),hex=True).representative_point();s._pow('r',a.orig_id(),g.y,g.x,{x.k:x.v for x in t})
        except Exception as e: pass
h=H()
for F in FS: h.apply_file(F,locations=True,idx='flex_mem')
# de-duplicate places of worship and buildings seen in two files
_s=set();h.pow=[p for p in h.pow if not ((p[0],p[1]) in _s or _s.add((p[0],p[1])))]
h.bld=list(dict.fromkeys(map(tuple,h.bld)))
json.dump(h.bld,open(O+'osm_bld.json','w'))
json.dump(h.pow,open(O+'osm_pow.json','w'),ensure_ascii=False)
json.dump(h.other,open(O+'osm_pow_other.json','w'),ensure_ascii=False)
json.dump(h.st,open(O+'osm_stations.json','w'),ensure_ascii=False)
json.dump([[k[0],k[1],k[2],v[0],v[1]] for k,v in h.addr.items()],open(O+'osm_addr.json','w'),ensure_ascii=False)
lines=[]
for t,ws in h.rels:
    lines.append({'name':t.get('name'),'ref':t.get('ref'),'colour':t.get('colour'),'route':t.get('route'),'network':t.get('network'),'segs':[h.ways[w] for w in ws if w in h.ways]})
json.dump(lines,open(O+'osm_routes.json','w'),ensure_ascii=False)
json.dump([[t,g] for t,g in h.adm],open(O+'osm_admin.json','w'),ensure_ascii=False)
ids=list(h.nodes);idx={k:i for i,k in enumerate(ids)}
np.save(O+'net/nodes.npy',np.array([h.nodes[k] for k in ids]))
np.save(O+'net/edges.npy',np.array([(idx[a],idx[b],d) for a,b,d in h.edges]))
print('pow',len(h.pow),'other',len(h.other),'stations',len(h.st),'addr',len(h.addr),'routes',len(lines),'admin',len(h.adm),'net',len(ids),len(h.edges))
