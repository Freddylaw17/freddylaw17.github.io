import json,subprocess,os
from shapely.geometry import shape,box
from shapely.ops import unary_union
d=json.load(open('/tmp/li/raw/cod/per_admin3.geojson'))
U=unary_union([shape(f['geometry']) for f in d['features'] if f['properties']['adm2_name'] in('Lima','Callao')])
print(U.bounds)
inside=box(-77.26,-12.42,-76.56,-11.7)
rest=U.difference(inside)
st=0.05;x0,y0,x1,y1=rest.bounds;n=0
import numpy as np
for x in np.arange(x0,x1,st):
  for y in np.arange(y0,y1,st):
    b=box(x,y,x+st,y+st)
    if b.intersects(rest):
      f='/tmp/li/raw/api/%.2f_%.2f.osm'%(x,y)
      if not os.path.exists(f): print(f'{x:.3f},{y:.3f},{x+st:.3f},{y+st:.3f}',file=open('/tmp/li/raw/tiles.txt','a'))
      n+=1
print('tiles',n)
