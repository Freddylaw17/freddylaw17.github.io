import osmium,json
from shapely import wkb
wkbf=osmium.geom.WKBFactory()
class H(osmium.SimpleHandler):
    def __init__(s): super().__init__();s.adm=[]
    def area(s,a):
        t=a.tags
        if t.get('boundary')=='administrative' and t.get('admin_level') in ('4','8','9') and not a.from_way():
            try: s.adm.append(({x.k:x.v for x in t},wkbf.create_multipolygon(a)))
            except Exception as e: print('bad',t.get('name'),e)
h=H();h.apply_file('/tmp/bu/raw/tiles/adm.osm',locations=True,idx='flex_mem')
json.dump([[t,g] for t,g in h.adm],open('/tmp/bu/osm_admin.json','w'),ensure_ascii=False)
print(len(h.adm),[ (t.get('admin_level'),t.get('name')) for t,g in h.adm if t.get('admin_level')!='8'])
