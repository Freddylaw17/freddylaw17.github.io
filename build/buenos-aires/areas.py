# Census fracciones (INDEC 2022 cartography) of CABA + 24 partidos; population from INDEC radio records (indicator 187, private dwellings);
# names from OSM barrios (CABA, admin_level 10) / localidades (GBA, admin_level 8); resident points = radio representative points.
import json,collections,re
from shapely.geometry import shape
from shapely.ops import unary_union
from shapely import wkb
from shapely.strtree import STRtree
R='/tmp/ba/raw/';O='/tmp/ba/'
D=json.load(open(R+'dcodes.json'))
pop={x['path_97069']:x['value'] for x in json.load(open(O+'r187.json'))['body']['data']}
rad=json.load(open(R+'radios.json'))['features'];fr=json.load(open(R+'frac.json'))['features']
G=collections.defaultdict(list);P=collections.Counter();pts=[];miss=0
for f in rad:
    p=f['properties'];c=p['cod_indec'];g=shape(f['geometry']).buffer(0)
    v=pop.get(c)
    if v is None: miss+=1;v=0
    P[c[:7]]+=v
    if v>0:
        rp=g.representative_point();pts.append([round(rp.y,6),round(rp.x,6),v,c[:7],c])
FG={f['properties']['cod_indec']:shape(f['geometry']).buffer(0) for f in fr}
ADM=[(t,wkb.loads(g,hex=True)) for t,g in json.load(open(O+'osm_admin.json'))]
CABA=unary_union([g for k,g in FG.items() if k[:2]=='02'])
ACC={'Agronomia':'Agronomía','San Cristobal':'San Cristóbal','Constitucion':'Constitución','Nuñez':'Núñez','Nunez':'Núñez','Velez Sarsfield':'Vélez Sarsfield','Villa Pueyrredon':'Villa Pueyrredón','Villa Gral. Mitre':'Villa General Mitre','Villa Gral Mitre':'Villa General Mitre','Monte Castro':'Monte Castro','Parque Chacabuco':'Parque Chacabuco','San Nicolas':'San Nicolás','Coghlan':'Coghlan','Saavedra':'Saavedra','Villa Ortuzar':'Villa Ortúzar','Villa Santa Rita':'Villa Santa Rita','Parque Avellaneda':'Parque Avellaneda','Villa Lugano':'Villa Lugano','Villa Riachuelo':'Villa Riachuelo','Villa Soldati':'Villa Soldati','Nueva Pompeya':'Nueva Pompeya','Boca':'La Boca','La Boca':'La Boca','Paternal':'La Paternal','La Paternal':'La Paternal','Villa Devoto':'Villa Devoto','Villa Crespo':'Villa Crespo','Villa del Parque':'Villa del Parque','Velez Sársfield':'Vélez Sarsfield','Versalles':'Versalles','Floresta':'Floresta','Flores':'Flores','Caballito':'Caballito','Almagro':'Almagro','Boedo':'Boedo','Balvanera':'Balvanera','Recoleta':'Recoleta','Retiro':'Retiro','Palermo':'Palermo','Belgrano':'Belgrano','Colegiales':'Colegiales','Chacarita':'Chacarita','Barracas':'Barracas','Parque Patricios':'Parque Patricios','San Telmo':'San Telmo','Monserrat':'Monserrat','Puerto Madero':'Puerto Madero','Mataderos':'Mataderos','Liniers':'Liniers','Villa Real':'Villa Real','Villa Luro':'Villa Luro','Parque Chas':'Parque Chas','Villa Urquiza':'Villa Urquiza','Villa General Mitre':'Villa General Mitre'}
import unicodedata
def tc(n):
    n=n.strip().title().replace(' Del ',' del ').replace(' De ',' de ')
    return ACC.get(n,n)
bar=[(tc(f['properties']['nombre']),shape(f['geometry']).buffer(0)) for f in json.load(open(R+'barrios.geojson'))['features']]
print(sorted(x[0] for x in bar))
loc=[(t['name'],g) for t,g in ADM if t.get('admin_level')=='8' and not g.representative_point().within(CABA)]
print('barrios',len(bar),'localidades',len(loc))
def label(g,L):
    tr=STRtree([x[1] for x in L]);best=None;ba=0
    for i in tr.query(g):
        a=g.intersection(L[i][1]).area
        if a>ba: ba=a;best=L[i][0]
    return best
A=[]
for k,g in FG.items():
    dn=D[k[:5]];caba=k[:2]=='02'
    nm=label(g,bar if caba else loc) or dn
    A.append(dict(id=k,frac=int(k[5:7]),place=nm,b=('Comuna '+dn.split()[-1]) if caba else dn,city='CABA' if caba else 'GBA',dcode=k[:5],pop=int(P[k]),geom=g.wkt))
cnt=collections.Counter((a['b'],a['place']) for a in A)
for a in A:
    a['name']=a['place']+(' (tract %d)'%a['frac'] if cnt[(a['b'],a['place'])]>1 else '')
A.sort(key=lambda a:a['id'])
json.dump(A,open(O+'areas.json','w'),ensure_ascii=False);json.dump(pts,open(O+'respts.json','w'))
print(len(A),sum(a['pop'] for a in A),'radios missing pop',miss,'zero-pop fracs',sum(a['pop']==0 for a in A))
print(collections.Counter(a['city'] for a in A),sum(a['pop'] for a in A if a['city']=='CABA'))
print([a['name']+'/'+a['b'] for a in A[:5]],[a['name']+'/'+a['b'] for a in A[-5:]])
