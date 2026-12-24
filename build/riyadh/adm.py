import osmium,collections,sys
BB=(24.2,46.2,25.3,47.4)
c=collections.Counter();ex=collections.defaultdict(list)
class H(osmium.SimpleHandler):
    def area(s,a):
        t=a.tags
        b=t.get('boundary');p=t.get('place')
        if b!='administrative' and p not in('suburb','neighbourhood','quarter','city'):return
        la=None
        try:
            for o in a.outer_rings():
                n=next(iter(o));la,lo=n.lat,n.lon;break
        except Exception:return
        if la is None:return
        if not(BB[0]<=la<=BB[2] and BB[1]<=lo<=BB[3]):return
        k=(b,t.get('admin_level'),p)
        c[k]+=1
        if len(ex[k])<6: ex[k].append((t.get('name'),t.get('name:en')))
H().apply_file(sys.argv[1],locations=True)
for k,v in c.most_common(): print(k,v,ex[k])
