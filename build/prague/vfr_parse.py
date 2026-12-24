# RÚIAN exchange file (ČÚZK VFR, obec Praha 554782, 30 Nov 2026): city districts (MOMC, 57) and cadastral areas (KÚ, 112) with boundaries,
# S-JTSK (EPSG:5514) -> WGS84
import re,json
from shapely.geometry import Polygon,MultiPolygon,mapping
from shapely.ops import transform,unary_union
from pyproj import Transformer
T=Transformer.from_crs(5514,4326,always_xy=True)
f=open('/tmp/pr/raw/20261130_OB_554782_UKSH.xml','rb');f.seek(1129380);s=f.read(3705479-1129380).decode()
def polys(g):
    out=[]
    for sm in re.finditer(r'<gml:Polygon\b.*?</gml:Polygon>',g,re.S):
        rings=[]
        for rg in re.finditer(r'<gml:(exterior|interior)>(.*?)</gml:\1>',sm.group(0),re.S):
            pts=[]
            for pl in re.finditer(r'<gml:pos(?:List)?[^>]*>(.*?)</gml:pos(?:List)?>',rg.group(2),re.S):
                v=list(map(float,pl.group(1).split()));pts+=list(zip(v[0::2],v[1::2]))
            if len(pts)>=4: rings.append(pts)
        if rings: out.append(Polygon(rings[0],rings[1:]).buffer(0))
    return unary_union(out)
res={}
for tag,pre in (('Momc','mci'),('KatastralniUzemi','kui')):
    L=[]
    for m in re.finditer(r'<vf:%s gml:id=[^>]*>(.*?)</vf:%s>'%(tag,tag),s,re.S):
        b=m.group(1);kod=re.search(r'<%s:Kod>(\d+)<'%pre,b).group(1);nm=re.search(r'<%s:Nazev>([^<]+)<'%pre,b).group(1)
        g=re.search(r'<%s:Geometrie>(.*?)</%s:Geometrie>'%(pre,pre),b,re.S)
        gg=re.search(r'OriginalniHranice>(.*?)</%s:OriginalniHranice'%pre,g.group(1),re.S) if g else None
        geo=polys(gg.group(1) if gg else (g.group(1) if g else ''))
        if geo.is_empty: print('no geom',tag,nm);continue
        geo=transform(lambda x,y,z=None:T.transform(x,y),geo)
        L.append(dict(kod=kod,n=nm,geom=mapping(geo)))
    res[tag]=L;print(tag,len(L),L[0]['n'])
json.dump(res,open('/tmp/pr/raw/vfr_units.json','w'),ensure_ascii=False)
