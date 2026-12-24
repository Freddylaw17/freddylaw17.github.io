# parse Kartverket grunnkretser WFS (Oslo) into GeoDataFrame; assign Oslo kommune delbydel by grunnkrets code
import re,json,geopandas as gpd,pandas as pd
from shapely.geometry import Polygon,MultiPolygon
from shapely.ops import unary_union
import xml.etree.ElementTree as ET
ns={'gml':'http://www.opengis.net/gml/3.2','app':'https://skjema.geonorge.no/SOSI/produktspesifikasjon/StatEnheterGrunnkretser/20240101','wfs':'http://www.opengis.net/wfs/2.0'}
T=ET.parse('/tmp/os/raw/gk.gml').getroot()
def ring(e):
    v=[float(x) for x in e.find('.//gml:posList',ns).text.split()]
    return [(v[i],v[i+1]) for i in range(0,len(v),2)]  # posList is lon lat
rows=[]
for g in T.iter('{%s}Grunnkrets'%ns['app']):
    nr=g.find('.//app:grunnkretsnummer',ns).text;nm=g.find('.//app:grunnkretsnavn',ns).text
    polys=[]
    for p in g.iter('{%s}Polygon'%ns['gml']):
        ext=ring(p.find('gml:exterior',ns));ints=[ring(i) for i in p.findall('gml:interior',ns)]
        polys.append(Polygon(ext,ints))
    geom=unary_union([p.buffer(0) for p in polys])
    rows.append(dict(gk=nr,gn=nm,geometry=geom))
G=gpd.GeoDataFrame(rows,crs=4326)
print(len(G),G.gk.head().tolist(),G.total_bounds)
cl=json.load(open('/tmp/os/raw/cl_delbydel.json'))['values']
m={}
for v in cl:
    for c in v['valueMap']: m['0'+c]=(v['code'],v['label'])
G['dbd']=G.gk.map(lambda k:m.get(k,(None,None))[0]);G['dbn']=G.gk.map(lambda k:m.get(k,(None,None))[1])
print('unmatched',G.dbd.isna().sum(),G[G.dbd.isna()].gk.tolist()[:30])
G.to_pickle('/tmp/os/gk.pkl')
