import json
from shapely.geometry import LineString,Polygon,MultiPolygon
from shapely.ops import polygonize,unary_union
E=json.load(open('/tmp/at/raw/adm_geom.json'))['elements']
out=[]
for e in E:
    if e['type']!='relation':continue
    ls=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e['members'] if m['type']=='way' and m.get('geometry') and m.get('role') in ('outer','')]
    inn=[LineString([(p['lon'],p['lat']) for p in m['geometry']]) for m in e['members'] if m['type']=='way' and m.get('geometry') and m.get('role')=='inner']
    try:
        g=unary_union(list(polygonize(unary_union(ls))))
        if inn:
            h=unary_union(list(polygonize(unary_union(inn))))
            g=g.difference(h)
    except Exception as ex: print('fail',e['tags'].get('name'),ex);continue
    if g.is_empty: print('empty',e['tags'].get('name'));continue
    out.append(dict(id=e['id'],t=e['tags'],g=g.wkb_hex))
json.dump(out,open('/tmp/at/osm_admin.json','w'),ensure_ascii=False)
from shapely import wkb
A={o['t'].get('name'):wkb.loads(o['g'],hex=True) for o in out}
att=A['Περιφέρεια Αττικής'];print('attica area deg2',att.area)
for o in out:
    if o['t'].get('admin_level')=='6':print(o['t']['name'],o['t'].get('name:en'),round(wkb.loads(o['g'],hex=True).intersection(att).area/wkb.loads(o['g'],hex=True).area,2))
