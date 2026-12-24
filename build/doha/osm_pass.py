# one pass over the UAE extract: buildings (centroids, tags), drive network, metro/tram lines and stations, inside Dubai emirate bbox
import osmium,json,math,pickle
BB=(24.4,50.7,26.25,51.7)
inb=lambda la,lo:BB[0]<=la<=BB[2] and BB[1]<=lo<=BB[3]
DRIVE={'motorway','motorway_link','trunk','trunk_link','primary','primary_link','secondary','secondary_link','tertiary','tertiary_link','unclassified','residential','living_street','service'}
bld=[];nodes={};edges=[];rail=[];st=[];routes=[]
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if (t.get('railway') in('station','halt','tram_stop') or t.get('public_transport')=='station') and inb(n.location.lat,n.location.lon):
            st.append((n.location.lat,n.location.lon,{x.k:x.v for x in t}))
    def way(s,w):
        t=w.tags
        try: pts=[(n.ref,n.location.lat,n.location.lon) for n in w.nodes]
        except Exception: return
        if not pts or not inb(pts[0][1],pts[0][2]): return
        hw=t.get('highway')
        if hw in DRIVE and t.get('access') not in('private','no'):
            ow=t.get('oneway')=='yes' or hw in('motorway','motorway_link')
            for (a,la1,lo1),(b,la2,lo2) in zip(pts,pts[1:]):
                nodes[a]=(la1,lo1);nodes[b]=(la2,lo2)
                d=math.hypot((la1-la2)*110574,(lo1-lo2)*111320*0.906)
                edges.append((a,b,d,0 if ow else 1))
        if t.get('railway') in('subway','light_rail','tram','monorail'):
            rail.append(([(p[1],p[2]) for p in pts],{x.k:x.v for x in t}))
        b=t.get('building')
        if b and w.is_closed():
            la=sum(p[1] for p in pts)/len(pts);lo=sum(p[2] for p in pts)/len(pts)
            bld.append((la,lo,b,t.get('building:levels'),t.get('name',''),t.get('name:en','')))
    def relation(s,r):
        t=r.tags
        if t.get('type')=='route' and t.get('route') in('subway','light_rail','tram','monorail'):
            routes.append(({x.k:x.v for x in t},[m.ref for m in r.members if m.type=='w']))
H().apply_file('/tmp/dq/raw/qatar.osm.pbf',locations=True,idx='flex_mem')
pickle.dump(dict(bld=bld,nodes=nodes,edges=edges,rail=rail,st=st,routes=routes),open('/tmp/dq/osm.pkl','wb'))
print(len(bld),len(nodes),len(edges),len(rail),len(st),len(routes))
for r in routes: print(r[0].get('name'),r[0].get('colour'),r[0].get('ref'),len(r[1]))
