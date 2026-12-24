# Combine census address list (CNEFE 2022) churches with OpenStreetMap and Overture names; add OSM-only and Overture-only churches.
import pickle,sys,math,re,collections,json
sys.path.insert(0,'/tmp/sp/build');from classify import classify,norm
import numpy as np
from scipy.spatial import cKDTree
M=pickle.load(open('work/matched.pkl','rb'));m=M['m'];ovu=M['ov_un']
O=pickle.load(open('work/osm.pkl','rb'))['pow']
import geopandas as gpd
from shapely.geometry import Point
from shapely.prepared import prep
Dg=gpd.read_file('raw/SP_distritos.gpkg');Dg=Dg[Dg.CD_MUN=='3550308']
city=prep(Dg.union_all())
P=lambda la,lo:[lo*math.cos(math.radians(-23.55))*111320,la*110574]
DEN={'catholic':'C','roman_catholic':'C','baptist':'B','lutheran':'L','methodist':'W','presbyterian':'P','reformed':'P','anglican':'E','episcopal':'E','pentecostal':'T','assemblies_of_god':'G','seventh_day_adventist':'D','adventist':'D','orthodox':'O','greek_orthodox':'O','russian_orthodox':'O','armenian_apostolic':'O','coptic_orthodox':'O','maronite':'C','evangelical':'F','protestant':'F','congregational':'P','nazarene':'W','quadrangular':'T','jehovahs_witness':'XN','mormon':'XN','latter_day_saints':'XN','spiritist':'XO','new_apostolic':'XN','christian_congregation':'K'}
osm=[]
for typ,i,la,lo,t in O:
    rel=t.get('religion');nm=t.get('name') or ''
    if rel and rel!='christian': continue
    if not city.contains(Point(lo,la)): continue
    k=DEN.get(t.get('denomination',''),None)
    k2=classify(nm) if nm else '?';k2='C' if k2=='Cw' else k2
    if k is None or (k in ('F',) and k2 not in ('?','XO','XN','XA','XU')): k=k2
    if k2 in ('XO','XN','XA'): k=k2
    if rel is None and k in ('?','I','F') : continue  # no religion tag and no clear church name
    osm.append(dict(id=typ+str(i),name=nm,k=k,la=la,lo=lo,w=t.get('website') or t.get('contact:website') or '',den=t.get('denomination',''),bld=typ=='w'))
print('osm christian',len(osm),collections.Counter(o['k'] for o in osm).most_common())
# match OSM to census churches (same family or census generic, 60 m; 120 m Catholic)
T=cKDTree(np.array([P(c['la'],c['lo']) for c in m]));used=set();osm_only=[]
for o in osm:
    if o['k'] in ('XO','XN','XA','XU'): continue
    best=None
    for j in T.query_ball_point(P(o['la'],o['lo']),120 if o['k']=='C' else 60):
        c=m[j]
        if j in used: continue
        if not(c['k']==o['k'] or c['k'] in ('I','F') or o['k'] in ('?','I','F')): continue
        d=math.dist(P(c['la'],c['lo']),P(o['la'],o['lo']))
        s=(2 if c['k']==o['k'] else 0)-d/40
        if best is None or s>best[0]: best=(s,j,d)
    if best:
        used.add(best[1]);c=m[best[1]];c['osm']=o
        if c['k'] in ('I','F') and o['k'] not in ('?','I','F'): c['k']=o['k'];c['kby']='osm'
    else: osm_only.append(o)
print('osm matched',len(used),'osm only',len(osm_only))
# Overture-only candidates
BAD=re.compile(r'\b(INSTITUTO|INSPETORIA|CONGREGACAO D[EOA]S? (NOSSA|IRMAS|PADRES|RELIGIOSAS)|IRMAS|LIVRARIA|FEIRA|ESCOLA|COLEGIO|CRECHE|SEMINARIO|FACULDADE|RADIO|TV|GRAVADORA|CORAL|MOVIMENTO|PASTORAL|GRUPO|EVENTOS|LOJA|MODA|STORE|ESTUDIO|STUDIO|PRODUCOES|BAND|BANDA|MINISTERIO DE LOUVOR|LOUVOR|JOVENS|JUVENTUDE|ADOLESCENTES|KIDS|ESCOLINHA|ACAMPAMENTO|RETIRO|CHACARA|CASA DE RECUPERACAO|RECUPERACAO|CLINICA|LAR\b|ASSOCIACAO|FUNDACAO|ONG|PROJETO|ACAO SOCIAL|SOCIAL|CENTRO DE TREINAMENTO|CONVENCAO|CONSELHO|SECRETARIA|SEDE ADMINISTRATIVA|ESCRITORIO|NOTICIAS|ESTACA|PADRE|PASTORA?\b|BISPO|APOSTOLO|MISSIONARIA \w+$|CURSO|CAPELANIA|UNIVERSIDADE|CONVENTO|MOSTEIRO|DIOCESE|ARQUIDIOCESE|MITRA|CURIA|REGIAO EPISCOPAL|SETOR)\b')
ovo=[o for o in ovu if o['k'] not in ('?','XO','XN','XA','XU') and o['conf']>=0.7 and (o['bc'] in ('christian_place_of_worship','religious_organization','place_of_worship',None)) and not BAD.search(norm(o['name']))]
# do not add Overture-only within 60 m of any census/OSM church of same or generic family
allpts=m+[dict(la=o['la'],lo=o['lo'],k=o['k']) for o in osm_only]
T2=cKDTree(np.array([P(c['la'],c['lo']) for c in allpts]))
add=[];
for o in sorted(ovo,key=lambda o:-o['conf']):
    near=[allpts[j] for j in T2.query_ball_point(P(o['la'],o['lo']),60) if allpts[j]['k'] in (o['k'],'I','F') or o['k'] in ('F','I')]
    near+= [a for a in add if math.dist(P(a['la'],a['lo']),P(o['la'],o['lo']))<60 and a['k']==o['k']]
    if near: continue
    add.append(o)
print('overture only added',len(add),collections.Counter(o['k'] for o in add).most_common())
pickle.dump(dict(m=m,osm_only=[o for o in osm_only],ov_only=add,excl=M['excl'],allc=M['allc']),open('work/final.pkl','wb'))
