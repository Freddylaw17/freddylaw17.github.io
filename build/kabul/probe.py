import osmium,sys,collections
BB=(34.35,68.95,34.70,69.45)
inb=lambda la,lo:BB[0]<=la<=BB[2] and BB[1]<=lo<=BB[3]
fab=osmium.geom.WKBFactory()
cnt=collections.Counter();ex=collections.defaultdict(list)
class H(osmium.SimpleHandler):
    def node(s,n):
        t=n.tags
        if not n.location.valid() or not inb(n.location.lat,n.location.lon):return
        if t.get('amenity')=='place_of_worship' and t.get('religion')!='muslim':print('POW',n.id,dict(t))
        if 'place' in t: cnt['place_'+t['place']]+=1
    def area(s,a):
        t=a.tags
        if t.get('boundary')=='administrative' or t.get('place') in ('suburb','quarter','neighbourhood'):
            try:
                from shapely import wkb
                g=wkb.loads(fab.create_multipolygon(a),hex=True);c=g.representative_point()
            except Exception: return
            if not inb(c.y,c.x):return
            k=(t.get('admin_level'),t.get('place'));cnt[k]+=1;ex[k].append((t.get('name:en') or t.get('name'),round(g.area*1e4,1)))
        if t.get('building') in ('church','chapel','cathedral') or (t.get('amenity')=='place_of_worship' and t.get('religion')!='muslim'):
            print('POWA',a.orig_id(),dict(t))
H().apply_file(sys.argv[1],locations=True)
print(cnt)
for k,v in ex.items(): print(k,len(v),v[:40])
