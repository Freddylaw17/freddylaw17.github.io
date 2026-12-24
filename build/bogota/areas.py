# Bogotá D.C. areas = Catastro sectores catastrales (1,230), with DANE CNPV 2018 block (manzana) and rural-section counts added by centroid.
import json,glob,sqlite3,struct,collections,pickle
from shapely.geometry import shape
from shapely import wkb
from shapely.strtree import STRtree
from shapely.geometry import Point
R='/tmp/bo/raw/';W='/tmp/bo/work/'
def gp(b):
    flags=b[3]; et=(flags>>1)&7; n={0:0,1:32,2:48,3:48,4:64}[et]
    return wkb.loads(bytes(b[8+n:]))
sec=[f for g in sorted(glob.glob(R+'sec_*.geojson')) for f in json.load(open(g))['features']]
loc=json.load(open(R+'loc_0.geojson'))['features']; upz=json.load(open(R+'upz_0.geojson'))['features']
L=[(f['properties']['LOCNOMBRE'],shape(f['geometry']).buffer(0)) for f in loc]
U=[(f['properties']['CODIGO_UPZ'],f['properties']['NOMBRE'],shape(f['geometry']).buffer(0)) for f in upz]
areas=[]
for f in sec:
    p=f['properties']; g=shape(f['geometry']).buffer(0)
    if g.is_empty: continue
    c=g.representative_point()
    lo=max(L,key=lambda x:x[1].intersection(g).area)[0]
    uz=[u for u in U if u[2].contains(c)]
    areas.append(dict(id=p['SCACODIGO'],typ=p['SCATIPO'],name=p['SCANOMBRE'],geom=g,loc=lo,upz=(uz[0][0],uz[0][1]) if uz else None,c=collections.Counter()))
T=STRtree([a['geom'] for a in areas])
V=['TP27_PERSO','TVIVIENDA','TP19_EE_E1','TP19_EE_E2','TP19_EE_E3','TP19_EE_E4','TP19_EE_E5','TP19_EE_E6','TP19_EE_E9','TP34_1_EDA','TP34_2_EDA','TP34_3_EDA','TP34_4_EDA','TP34_5_EDA','TP34_6_EDA','TP34_7_EDA','TP34_8_EDA','TP34_9_EDA','TP51PRIMAR','TP51SECUND','TP51SUPERI','TP51POSTGR','TP51_13_ED','TP51_99_ED','TP19_INTE1','TP19_INTE2']
def put(la,lo,vals,blocks):
    pt=Point(lo,la); hit=[i for i in T.query(pt) if areas[i]['geom'].contains(pt)]
    if not hit:
        i=int(T.nearest(pt)); 
    else: i=hit[0]
    a=areas[i]
    for k,v in vals.items(): a['c'][k]+=v or 0
    blocks.append((la,lo,vals['TP27_PERSO'] or 0,i))
blocks=[]
c=sqlite3.connect(R+'MGN_ANM_MANZANA (Geopackage).gpkg'); t='MGN_ANM_MANZANA (Geopackage)'
for row in c.execute(f'select LATITUD,LONGITUD,'+','.join(V)+f' from "{t}" where DPTO_CCDGO="11"'):
    put(row[0],row[1],dict(zip(V,row[2:])),blocks)
c=sqlite3.connect(R+'MGN_ANM_SECCION_RURAL (Geopackage).gpkg'); t=c.execute('select table_name from gpkg_contents').fetchone()[0]
VR=['STP27_PERS','STVIVIENDA','STP19_EE_1','STP19_EE_2','STP19_EE_3','STP19_EE_4','STP19_EE_5','STP19_EE_6','STP19_EE_9','STP34_1_ED','STP34_2_ED','STP34_3_ED','STP34_4_ED','STP34_5_ED','STP34_6_ED','STP34_7_ED','STP34_8_ED','STP34_9_ED','STP51_PRIM','STP51_SECU','STP51_SUPE','STP51_POST','STP51_13_E','STP51_99_E','STP19_INT1','STP19_INT2']
rural=[]
for row in c.execute(f'select geom,LATITUD,LONGITUD,'+','.join(VR)+f' from "{t}" where DPTO_CCDGO="11"'):
    g=gp(row[0]); vals=dict(zip(V,row[3:]))
    # spread rural section residents over the sectors it overlaps, by area
    hits=[(i,areas[i]['geom'].intersection(g).area) for i in T.query(g)]
    hits=[(i,x) for i,x in hits if x>0]; tot=sum(x for _,x in hits)
    rural.append((g,vals))
    if not tot: put(row[1],row[2],vals,blocks); continue
    for i,x in hits:
        for k,v in vals.items(): areas[i]['c'][k]+=(v or 0)*x/tot
print('areas',len(areas),'pop',round(sum(a['c']['TP27_PERSO'] for a in areas)),'blocks',len(blocks))
print(collections.Counter(a['loc'] for a in areas).most_common(25))
pickle.dump(dict(areas=areas,blocks=blocks,rural=rural),open(W+'areas.pkl','wb'))
