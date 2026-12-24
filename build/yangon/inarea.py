# Keep churches that fall inside the 655 mapped units of Yangon City.
import json
from shapely.geometry import shape,Point
from shapely.ops import unary_union
W='/tmp/ygn/work/'
U=unary_union([shape(f['geometry']).buffer(0) for f in json.load(open(W+'areas.json'))['features']]).buffer(0.0005)
CH=json.load(open(W+'churches.json'));IN=[c for c in CH if U.contains(Point(c['lo'],c['la']))]
print('in city',len(IN),'outside',[c['n'] for c in CH if c not in IN])
json.dump(IN,open(W+'churches_in.json','w'),ensure_ascii=False)
