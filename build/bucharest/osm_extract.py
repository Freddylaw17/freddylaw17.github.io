# one pass over the Overpass tiles (Bucharest + Ilfov): Christian places of worship, rail stations and lines,
# addresses (for placing listed churches), residential buildings (for placing residents), walking network
import osmium,json,math,numpy as np,glob,re
from shapely import wkb
O='/tmp/bu/'
WALK_BAD={'motorway','motorway_link','trunk','trunk_link','construction','proposed','raceway','bus_guideway','corridor','platform','abandoned','razed','bridleway'}
wkbf=osmium.geom.WKBFactory()
pow_={};other={};st={};addr={};nodes={};edges={};bld={};ways={};rels={}
class H(osmium.SimpleHandler):
    def _pow(s,k,i,la,lo,t):
        r=t.get('religion')
        if r in ('christian',None,''): pow_[(k,i)]=(k,i,la,lo,t)
        else: other[(k,i)]=(k,i,la,lo,r,t.get('name',''))
    def node(s,n):
        if not len(n.tags): return
        t={x.k:x.v for x in n.tags}
        if t.get('amenity')=='place_of_worship': s._pow('n',n.id,n.location.lat,n.location.lon,t)
        if 'addr:housenumber' in t and ('addr:street' in t or 'addr:place' in t): addr[(t.get('addr:city',''),t.get('addr:street') or t.get('addr:place'),t['addr:housenumber'])]=(n.location.lat,n.location.lon)
        if t.get('railway') in ('station','halt','tram_stop') or t.get('station')=='subway':
            st[n.id]=(round(n.location.lat,6),round(n.location.lon,6),t.get('name',''),t.get('railway',''),t.get('station',''),t.get('network',''),t.get('operator',''))
    def way(s,w):
        t=w.tags
        try:
            hw=t.get('highway')
            if hw and hw not in WALK_BAD and t.get('foot') not in ('no','private') and t.get('access') not in ('private','no') and t.get('area')!='yes' and w.id not in edges:
                pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes];E=[]
                for (a,la1,lo1),(b,la2,lo2) in zip(pts,pts[1:]):
                    nodes[a]=(la1,lo1);nodes[b]=(la2,lo2)
                    E.append((a,b,math.hypot((la1-la2)*111200,(lo1-lo2)*111320*math.cos(math.radians(la1)))))
                edges[w.id]=E
            if t.get('railway') in ('rail','light_rail','subway','tram') and t.get('service') is None:
                ways[w.id]=[[round(n.location.lon,5),round(n.location.lat,5)] for n in w.nodes]
            b=t.get('building')
            if b and w.is_closed() and w.id not in bld:
                cs=[(n.location.lat,n.location.lon) for n in w.nodes]
                la0=cs[0][0];kx=111320*math.cos(math.radians(la0))
                xs=[c[1]*kx for c in cs];ys=[c[0]*111200 for c in cs]
                ar=abs(sum(xs[i]*ys[i+1]-xs[i+1]*ys[i] for i in range(len(cs)-1)))/2
                try: lv=float((t.get('building:levels') or '0').split(';')[0].replace(',','.'))
                except: lv=0
                if ar>=30: bld[w.id]=(round(sum(c[0] for c in cs)/len(cs),6),round(sum(c[1] for c in cs)/len(cs),6),round(ar),lv,b)
            if t.get('amenity')=='place_of_worship' or ('addr:housenumber' in t and ('addr:street' in t or 'addr:place' in t)):
                cs=[(n.location.lat,n.location.lon) for n in w.nodes];la=sum(c[0] for c in cs)/len(cs);lo=sum(c[1] for c in cs)/len(cs)
                tt={x.k:x.v for x in t}
                if tt.get('amenity')=='place_of_worship': s._pow('w',w.id,la,lo,tt)
                if 'addr:housenumber' in tt: addr[(tt.get('addr:city',''),tt.get('addr:street') or tt.get('addr:place'),tt['addr:housenumber'])]=(la,lo)
        except osmium.InvalidLocationError: pass
    def relation(s,r):
        t=r.tags
        if t.get('type')=='route' and t.get('route') in ('train','light_rail','subway','tram'):
            rels[r.id]=({x.k:x.v for x in t},[m.ref for m in r.members if m.type=='w'])
    def area(s,a):
        t=a.tags
        try:
            if t.get('amenity')=='place_of_worship' and not a.from_way():
                g=wkb.loads(wkbf.create_multipolygon(a),hex=True).representative_point();s._pow('r',a.orig_id(),g.y,g.x,{x.k:x.v for x in t})
        except Exception: pass
for f in [O+'raw/tiles/pow.osm',O+'raw/tiles/rail.osm']:
    H().apply_file(f,locations=True,idx='flex_mem')
    print(f,len(pow_),len(bld),len(edges),flush=True)
json.dump(list(pow_.values()),open(O+'osm_pow.json','w'),ensure_ascii=False)
json.dump(list(other.values()),open(O+'osm_pow_other.json','w'),ensure_ascii=False)
json.dump(list(st.values()),open(O+'osm_stations.json','w'),ensure_ascii=False)
json.dump([[k[0],k[1],k[2],v[0],v[1]] for k,v in addr.items()],open(O+'osm_addr.json','w'),ensure_ascii=False)
lines=[{'name':t.get('name'),'ref':t.get('ref'),'colour':t.get('colour'),'route':t.get('route'),'network':t.get('network'),'segs':[ways[w] for w in ws if w in ways]} for t,ws in rels.values()]
json.dump(lines,open(O+'osm_routes.json','w'),ensure_ascii=False)
ids=list(nodes);idx={k:i for i,k in enumerate(ids)}
import os;os.makedirs(O+'net',exist_ok=True)
np.save(O+'net/nodes.npy',np.array([nodes[k] for k in ids]))
np.save(O+'net/edges.npy',np.array([(idx[a],idx[b],d) for E in edges.values() for a,b,d in E]))
print('pow',len(pow_),'other',len(other),'stations',len(st),'addr',len(addr),'routes',len(lines),'bld',len(bld),'net',len(ids))
