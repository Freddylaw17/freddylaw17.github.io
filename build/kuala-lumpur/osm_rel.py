# Centroids of Christian places of worship mapped as multipolygon relations (the first pass kept no location for them).
import osmium,json,sys
out={}
class H(osmium.SimpleHandler):
    def area(s,a):
        if a.from_way(): return
        t=a.tags
        if t.get('amenity')=='place_of_worship' and t.get('religion')=='christian' or t.get('building') in ('church','chapel','cathedral'):
            try:
                pts=[(n.lat,n.lon) for r in a.outer_rings() for n in r]
            except Exception: return
            if not pts: return
            la=sum(p[0] for p in pts)/len(pts);lo=sum(p[1] for p in pts)/len(pts)
            if 2.62<=la<=3.42 and 101.22<=lo<=101.92: out[a.orig_id()]=(la,lo)
H().apply_file(sys.argv[1],locations=True,idx='flex_mem')
json.dump(out,open('/tmp/kl/work/osm_rel.json','w'));print(len(out))
