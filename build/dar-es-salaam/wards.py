# 102 wards of Dar es Salaam Region (2022 census). Boundaries: OCHA/NBS COD-AB admin 3 (90 wards); where a COD ward now holds
# several 2022 wards, it is cut using the OpenStreetMap ward outline where one exists, else by nearest ward centre (citypopulation.de).
import json,re,collections,geopandas as gpd
from shapely import wkb
from shapely.geometry import Point,MultiPoint
from shapely.ops import unary_union,voronoi_diagram
cod=gpd.read_file('/tmp/dar/raw/cod/tza_admin3.geojson');cod=cod[cod.adm1_name.str.contains('Dar')].reset_index(drop=True)
A=json.load(open('/tmp/dar/osm_admin.json'))
def k(s): return re.sub(r'[^a-z]','',re.sub(r'\(.*?\)|\[.*?\]','',s.lower()))
O9={k(t['name']):wkb.loads(g,hex=True).buffer(0) for t,g in A if t.get('admin_level')=='9' and t.get('name')}
O9['gongolamboto']=O9.get('gongolamboto');O9['mjimwema']=O9.get('mjimwema')
W=json.load(open('/tmp/dar/raw/cp_wards.json'))
REG=unary_union(cod.geometry).buffer(0)
for w in W:
    pt=Point(w['lo'],w['la']);hit=cod[cod.contains(pt)]
    if not len(hit): hit=cod.iloc[[cod.distance(pt).idxmin()]]
    w['par']=int(hit.index[0])
ch=collections.defaultdict(list)
for w in W: ch[w['par']].append(w)
GEOM={};NOTE={}
for i,r in cod.iterrows():
    P=r.geometry.buffer(0);kids=ch.get(i,[])
    if not kids: NOTE[r.adm3_name]='no 2022 ward centre';continue
    if len(kids)==1: GEOM[kids[0]['code']]=P;continue
    got={}
    for w in kids:
        o=O9.get(k(w['name']))
        if o is not None:
            g=o.intersection(P)
            if g.area>0.15*o.area: got[w['code']]=g
    rest=P.difference(unary_union(list(got.values()))) if got else P
    todo=[w for w in kids if w['code'] not in got] or kids
    if len(todo)==1: got[todo[0]['code']]=unary_union([got.get(todo[0]['code'],Point(0,0).buffer(0)),rest])
    else:
        vd=voronoi_diagram(MultiPoint([Point(w['lo'],w['la']) for w in todo]),envelope=P.envelope.buffer(0.1))
        for cell in vd.geoms:
            w=[w for w in todo if cell.contains(Point(w['lo'],w['la']))][0]
            got[w['code']]=unary_union([got.get(w['code'],Point(0,0).buffer(0)),cell.intersection(rest)])
    for c,g in got.items(): GEOM[c]=g
    print(r.adm3_name,'->',[(w['name'],round(GEOM[w['code']].area*111.32*110.6,1),w['km2'],'osm' if O9.get(k(w['name'])) is not None else 'vor') for w in kids])
# COD wards with no 2022 centre: give to the touching ward with the longest shared border
for i,r in cod.iterrows():
    if r.adm3_name in NOTE:
        P=r.geometry.buffer(0);best=max(GEOM,key=lambda c:GEOM[c].buffer(0.0005).intersection(P).area)
        GEOM[best]=unary_union([GEOM[best],P]);print('merged',r.adm3_name,'into',[w['name'] for w in W if w['code']==best])
CN={'dar_es_salaam_city':'Ilala','kinondoni_municipal':'Kinondoni','temeke_municipal':'Temeke','ubungo_municipal':'Ubungo','kigamboni_municipal':'Kigamboni'}
out=[]
for w in W:
    g=GEOM[w['code']].buffer(0);a=g.area*111.32*110.6
    out.append(dict(id=w['code'],name=w['name'].split(' (')[0].split(' [')[0],b=CN[w['council']],pop=w['pop'],km2=a,km2cp=w['km2'],la=w['la'],lo=w['lo'],geom=g.wkt,cut=len(ch[w['par']])>1))
bad=[(o['name'],round(o['km2'],1),o['km2cp']) for o in out if o['km2cp'] and not 0.5<o['km2']/o['km2cp']<2]
print('area off by >2x vs citypopulation:',bad)
json.dump(out,open('/tmp/dar/wards.json','w'),ensure_ascii=False)
print(len(out),round(sum(o['km2'] for o in out)),sum(o['pop'] for o in out))
