import osmium,json,collections
class H(osmium.SimpleHandler):
    def __init__(s):
        super().__init__(); s.pc=collections.defaultdict(list); s.pow=[]; s.ways={}; s.rels=[]; s.st=[]; s.need=set()
    def tagsd(s,o): return {t.k:t.v for t in o.tags}
    def node(s,n):
        t=s.tagsd(n) if len(n.tags) else {}
        if not t: return
        if 'addr:postcode' in t: s.pc[t['addr:postcode']].append((n.location.lat,n.location.lon))
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian': s.pow.append(('n',n.id,n.location.lat,n.location.lon,t))
        if t.get('railway') in ('station','halt') or t.get('public_transport')=='station':
            if t.get('station') in ('subway','light_rail','monorail') or t.get('subway')=='yes' or t.get('light_rail')=='yes':
                s.st.append((n.location.lat,n.location.lon,t))
    def way(s,w):
        t=s.tagsd(w) if len(w.tags) else {}
        try: cs=[(nd.lat,nd.lon) for nd in w.nodes]
        except Exception: cs=[]
        if t.get('railway') in ('subway','light_rail','monorail','construction'): s.ways[w.id]=(cs,t)
        if not cs: return
        la=sum(c[0] for c in cs)/len(cs); lo=sum(c[1] for c in cs)/len(cs)
        if 'addr:postcode' in t: s.pc[t['addr:postcode']].append((la,lo))
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian': s.pow.append(('w',w.id,la,lo,t))
    def relation(s,r):
        t=s.tagsd(r)
        if t.get('type')=='route' and t.get('route') in ('subway','light_rail','monorail'):
            s.rels.append((t,[m.ref for m in r.members if m.type=='w']))
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian': s.pow.append(('r',r.id,None,None,t))
h=H(); h.apply_file('osm/sg.osm.pbf',locations=True)
pcs={k:[sum(c[0] for c in v)/len(v),sum(c[1] for c in v)/len(v)] for k,v in h.pc.items() if k.isdigit() and len(k)==6}
json.dump(pcs,open('osm/postcodes.json','w'))
json.dump(h.pow,open('osm/pow.json','w'))
lines=[]
for t,ws in h.rels:
    segs=[[[round(c[1],5),round(c[0],5)] for c in h.ways[w][0]] for w in ws if w in h.ways and h.ways[w][0]]
    lines.append({'name':t.get('name'),'ref':t.get('ref'),'colour':t.get('colour'),'route':t.get('route'),'segs':segs})
json.dump(lines,open('osm/routes.json','w'))
json.dump(h.st,open('osm/stations.json','w'))
print('postcodes',len(pcs),'pow',len(h.pow),'routes',len(lines),'stations',len(h.st))
for l in lines: print(l['name'],l['colour'],len(l['segs']))
