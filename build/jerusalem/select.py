# Greater Cairo study area: shiakhas (CAPMAS / OCHA COD-AB admin3) of Cairo Governorate, the urban qisms of Giza and Shubra El Kheima, El Khsous and El Obour (Qalyubia).
import json
from shapely.geometry import shape
from shapely.ops import unary_union
R='/tmp/cai/raw/cod/'
GIZA={'2101','2102','2103','2104','2105','2106','2107','2108','2109','2117','2119','2120','2121','2123'}
QAL={'1410','1411','1412','1416'}
def keep(p):
    s=p['adm2_srcid'];g=p['adm1_name']
    if g=='Cairo': return s!='199'
    if g=='Giza': return s in GIZA
    if g=='Qalyubia': return s in QAL
    return False
F=[f for f in json.load(open(R+'egy_admin3.geojson'))['features'] if keep(f['properties'])]
print(len(F))
u=unary_union([shape(f['geometry']).buffer(0) for f in F]);print(u.bounds)
json.dump(dict(type='FeatureCollection',features=F),open('/tmp/cai/work/sel3.json','w'))
