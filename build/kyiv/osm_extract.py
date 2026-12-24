import osmium,json
O='/tmp/ky/'
addr={};st={};ways={};rels={};pw={}
class H(osmium.SimpleHandler):
    def node(s,n):
        t={x.k:x.v for x in n.tags}
        if not t: return
        if 'addr:housenumber' in t and 'addr:street' in t: addr[(t['addr:street'],t['addr:housenumber'])]=(n.location.lat,n.location.lon)
        if t.get('railway') in ('station','halt') or t.get('station')=='subway':
            st[n.id]=(round(n.location.lat,6),round(n.location.lon,6),t.get('name',''),t.get('name:en',''),t.get('railway',''),t.get('station',''),t.get('network',''))
    def way(s,w):
        t=w.tags
        try:
            if t.get('railway') in ('rail','light_rail','subway','tram') and t.get('service') is None:
                ways[w.id]=[[round(n.location.lon,5),round(n.location.lat,5)] for n in w.nodes]
            if 'addr:housenumber' in t and 'addr:street' in t:
                cs=[(n.location.lat,n.location.lon) for n in w.nodes]
                addr[(t['addr:street'],t['addr:housenumber'])]=(sum(c[0] for c in cs)/len(cs),sum(c[1] for c in cs)/len(cs))
        except osmium.InvalidLocationError: pass
    def relation(s,r):
        t=r.tags
        if t.get('type')=='route' and t.get('route') in ('train','light_rail','subway'):
            rels[r.id]=({x.k:x.v for x in t},[m.ref for m in r.members if m.type=='w'])
H().apply_file(O+'raw/Kiew.osm.pbf',locations=True,idx='flex_mem')
json.dump([[k[0],k[1],v[0],v[1]] for k,v in addr.items()],open(O+'osm_addr.json','w'),ensure_ascii=False)
json.dump(list(st.values()),open(O+'osm_stations.json','w'),ensure_ascii=False)
lines=[{'name':t.get('name'),'name_en':t.get('name:en'),'ref':t.get('ref'),'colour':t.get('colour'),'route':t.get('route'),'network':t.get('network'),'segs':[ways[w] for w in ws if w in ways]} for t,ws in rels.values()]
json.dump(lines,open(O+'osm_routes.json','w'),ensure_ascii=False)
print('addr',len(addr),'st',len(st),'routes',len(lines))
import collections;print(collections.Counter((l['route'],l['network']) for l in lines).most_common(20))
