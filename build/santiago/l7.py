import osmium,pickle,collections
out={'lines':[],'st':[]}
class H(osmium.SimpleHandler):
    def node(s,n):
        t={x.k:x.v for x in n.tags}
        if ('construction' in t.get('railway','') or t.get('railway')=='proposed' or t.get('station')=='subway' and t.get('construction')) and t.get('name'):
            out['st'].append((n.location.lat,n.location.lon,t))
    def way(s,w):
        t={x.k:x.v for x in w.tags}
        if t.get('railway') in('construction','proposed') and t.get(t['railway'])in('subway','rail','light_rail'):
            out['lines'].append((w.id,[(nd.lat,nd.lon) for nd in w.nodes],t))
H().apply_file('/tmp/sc/raw/Santiago.osm.pbf',locations=True,idx='flex_mem')
print(len(out['lines']),collections.Counter((t.get('name'),t.get('railway'),t.get('construction') or t.get('proposed')) for _,_,t in out['lines']).most_common(15))
print(len(out['st']),[ (t.get('name'),t.get('railway'),t.get('line') ,t.get('construction:railway')) for _,_,t in out['st']][:40])
pickle.dump(out,open('/tmp/sc/work/l7.pkl','wb'))
