import osmium,time
t=time.time()
S,N,W,E_=-7.25,-6.55,38.95,39.65
ids=osmium.IdTracker();WS=set()
for o in osmium.FileProcessor('/tmp/dar/raw/coastal.osm.pbf').with_locations():
    if o.is_node():
        if S<o.location.lat<N and W<o.location.lon<E_ and len(o.tags): ids.add_node(o.id)
    elif o.is_way():
        try:
            if any(S<n.lat<N and W<n.lon<E_ for n in o.nodes): ids.add_way(o.id);WS.add(o.id)
        except osmium.InvalidLocationError: pass
    elif o.is_relation():
        t_=o.tags
        if t_.get('boundary')=='administrative' or t_.get('amenity')=='place_of_worship' or t_.get('type')=='route':
            if any(m.type=='w' and m.ref in WS for m in o.members): ids.add_relation(o.id)
print('pass1',time.time()-t)
ids.complete_backward_references('/tmp/dar/raw/coastal.osm.pbf',relation_depth=1)
with osmium.SimpleWriter('/tmp/dar/raw/dar.osm.pbf',overwrite=True) as w:
    for o in osmium.FileProcessor('/tmp/dar/raw/coastal.osm.pbf').with_filter(ids.id_filter()):
        w.add(o)
print('done',time.time()-t)
