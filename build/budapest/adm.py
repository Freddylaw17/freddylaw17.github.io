# Budapest: OSM administrative boundaries, city (admin_level 6), 23 districts (9) and the official neighbourhoods (városrészek, 10)
import osmium,json
from shapely import wkb
wkbf=osmium.geom.WKBFactory()
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.adm=[]
    def area(s,a):
        t=a.tags
        if t.get('boundary')=='administrative' and t.get('admin_level') in ('6','9','10') and not a.from_way():
            try: s.adm.append(({x.k:x.v for x in t},wkbf.create_multipolygon(a)))
            except Exception as e: print('bad',t.get('name'),e)
h=H();h.apply_file('/tmp/bp/raw/tiles/adm.osm',locations=True,idx='flex_mem')
json.dump([[t,g] for t,g in h.adm],open('/tmp/bp/osm_admin.json','w'),ensure_ascii=False)
import collections;print(len(h.adm),collections.Counter(t.get('admin_level') for t,g in h.adm))
