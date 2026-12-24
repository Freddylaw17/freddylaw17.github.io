# Jakarta OSM extract (download.openstreetmap.fr jakarta-latest.osm.pbf): Christian places of worship,
# rail lines + stations, Christian schools/colleges, walk network, building footprints on a 100 m grid.
import osmium,json,math,collections,numpy as np,sys
PBF=sys.argv[1] if len(sys.argv)>1 else '/tmp/jkt/osm/jakarta.osm.pbf'
W='/tmp/jkt/work/'
WALK_BAD={'motorway','motorway_link','trunk_link','construction','proposed','raceway','bus_guideway','corridor','platform'}
NONRES={'commercial','industrial','retail','warehouse','office','school','university','college','hospital','church','mosque','temple','religious','public','civic','government','garage','garages','parking','shed','roof','hangar','train_station','transportation','stadium','kiosk','service','supermarket','hotel','construction','factory','manufacture','sports_centre','chapel','cathedral','toilets','greenhouse','barn','farm_auxiliary','bunker','mall','gatehouse','grandstand','pavilion'}
nodes={};edges=[];pow_=[];rails={};rels=[];st=[];sch=[];grid=collections.defaultdict(float)
def tg(o): return {t.k:t.v for t in o.tags}
def isch(t):
    n=(t.get('name','')+' '+t.get('operator','')).lower()
    return t.get('religion')=='christian' or any(k in n for k in ('kristen','katolik','katholik','santa ','santo ','st. ','penabur','tarakanita','kanisius','marsudirini','theresia','ursulin','fransiskus','xaverius','yos sudarso','gonzaga','pangudi luhur','strada','regina pacis','tiara','mater dei','bellarminus','theologi','teologi','alkitab','bina bangsa sejahtera','bpk '))
class H(osmium.SimpleHandler):
    def node(s,n):
        if not len(n.tags): return
        t=tg(n)
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian': pow_.append(('n',n.id,n.location.lat,n.location.lon,t))
        if t.get('railway') in('station','halt') or t.get('public_transport')=='station':
            if t.get('railway') in('station','halt') or t.get('train')=='yes' or t.get('subway')=='yes' or t.get('light_rail')=='yes':
                st.append((n.location.lat,n.location.lon,t))
        if t.get('amenity') in('school','college','university') and isch(t): sch.append((n.location.lat,n.location.lon,t))
    def way(s,w):
        t=tg(w)
        try: cs=[(nd.ref,nd.lat,nd.lon) for nd in w.nodes]
        except osmium.InvalidLocationError: return
        if not cs: return
        hw=t.get('highway')
        if hw and hw not in WALK_BAD and t.get('foot')!='no' and t.get('access') not in('private','no') and t.get('area')!='yes':
            for (a,la1,lo1),(b,la2,lo2) in zip(cs,cs[1:]):
                nodes[a]=(la1,lo1);nodes[b]=(la2,lo2)
                edges.append((a,b,math.hypot((la1-la2)*110574,(lo1-lo2)*110400)))
        if t.get('railway') in('rail','subway','light_rail','monorail') and t.get('service') is None: rails[w.id]=([[round(c[2],5),round(c[1],5)] for c in cs],t)
        la=sum(c[1] for c in cs)/len(cs);lo=sum(c[2] for c in cs)/len(cs)
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian': pow_.append(('w',w.id,la,lo,t))
        if t.get('amenity') in('school','college','university') and isch(t): sch.append((la,lo,t))
        b=t.get('building')
        if b and b not in NONRES and t.get('amenity') is None and t.get('shop') is None and w.is_closed() and len(cs)>=4:
            # shoelace area (m2)
            ar=0
            for (_,y1,x1),(_,y2,x2) in zip(cs,cs[1:]): ar+=(x1*110400)*(y2*110574)-(x2*110400)*(y1*110574)
            ar=abs(ar)/2
            if 15<=ar<=20000:
                lv=t.get('building:levels')
                try: lv=min(float(lv),60)
                except: lv=None
                if lv is None: lv=12 if b=='apartments' else 1.5
                grid[(round(la/0.0009),round(lo/0.0009))]+=ar*lv
    def relation(s,r):
        t=tg(r)
        if t.get('type')=='route' and t.get('route') in('train','subway','light_rail','monorail'):
            rels.append((t,[m.ref for m in r.members if m.type=='w']))
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian': pow_.append(('r',r.id,None,None,t))
H().apply_file(PBF,locations=True)
ids=list(nodes);ix={k:i for i,k in enumerate(ids)}
np.save(W+'nodes.npy',np.array([nodes[k] for k in ids]));np.save(W+'edges.npy',np.array([(ix[a],ix[b],d) for a,b,d in edges]))
json.dump(pow_,open(W+'osm_pow.json','w'),ensure_ascii=False)
json.dump([[k[0]*0.0009,k[1]*0.0009,v] for k,v in grid.items()],open(W+'bgrid.json','w'))
lines=[]
for t,ws in rels:
    lines.append({'name':t.get('name'),'ref':t.get('ref'),'colour':t.get('colour'),'route':t.get('route'),'network':t.get('network'),'segs':[rails[w][0] for w in ws if w in rails]})
json.dump({'lines':lines,'st':st,'sch':sch,'railways':[[g,t.get('railway'),t.get('name')] for g,t in rails.values()]},open(W+'osm_layers.json','w'),ensure_ascii=False)
print('nodes',len(ids),'edges',len(edges),'pow',len(pow_),'grid',len(grid),'routes',len(lines),'st',len(st),'sch',len(sch))
for l in lines: print(l['route'],l['ref'],l['name'],l['colour'],l['network'],len(l['segs']))
