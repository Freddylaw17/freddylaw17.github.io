import osmium,pickle
DRIVE={'motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','unclassified','residential','living_street','service'}
edges=[]
class H(osmium.SimpleHandler):
    def way(s,w):
        t=w.tags;hw=t.get('highway')
        if hw not in DRIVE or t.get('access') in('private','no'):return
        try: pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
        except Exception: return
        edges.append((t.get('oneway')=='yes' or hw in('motorway','motorway_link'),pts))
H().apply_file('/tmp/rx/bahrain.osm.pbf',locations=True)
pickle.dump(edges,open('/tmp/rx/bh_edges.pkl','wb'));print(len(edges))
