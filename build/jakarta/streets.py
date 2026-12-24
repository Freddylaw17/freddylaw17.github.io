# Named streets in the Jakarta OSM extract, for placing churches whose register entry gives only a street address.
import osmium,json,collections
S=collections.defaultdict(list)
class H(osmium.SimpleHandler):
    def way(s,w):
        n=w.tags.get('name')
        if not n or not w.tags.get('highway'): return
        try: S[n.upper()].extend([(round(x.lat,5),round(x.lon,5)) for x in list(w.nodes)[::2]])
        except osmium.InvalidLocationError: pass
H().apply_file('/tmp/jkt/osm/jakarta.osm.pbf',locations=True)
json.dump(S,open('/tmp/jkt/work/streets.json','w'));print(len(S))
