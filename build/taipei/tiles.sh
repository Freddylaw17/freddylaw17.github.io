#!/bin/bash
cd /tmp/tp/raw/tiles
python3 - > list.txt <<'P'
import json
from shapely import wkt
from shapely.ops import unary_union
from shapely.geometry import box
A=json.load(open('/tmp/tp/admin.json'));U=unary_union([wkt.loads(a['geom']) for a in A if a['lv']=='4']).buffer(0.01)
la=24.67
while la<25.31:
    lo=121.28
    while lo<122.01:
        if U.intersects(box(lo,la,lo+0.08,la+0.08)): print(f"{la:.2f} {lo:.2f} {la+0.08:.2f} {lo+0.08:.2f}")
        lo+=0.08
    la+=0.08
P
wc -l list.txt
while read s w n e; do
  f=w_${s}_${w}.json; [ -s $f ] && continue
  /tmp/tp/tools/ov.sh $f "[out:json][timeout:200];way[highway][highway!~\"^(motorway|motorway_link|trunk_link|construction|proposed|raceway|bus_guideway|platform|elevator|busway|abandoned|disused)$\"][area!=yes]($s,$w,$n,$e);out geom qt;"
done < list.txt
echo ALLDONE
