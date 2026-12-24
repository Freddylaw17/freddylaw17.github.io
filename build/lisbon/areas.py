# Freguesias (Census 2021 / CAOP 2013 parishes) from BGRI 2021 subsections; residents points; indicators
import json,collections,re
from shapely.geometry import shape,mapping
from shapely.ops import unary_union
from shapely import wkt
d=json.load(open('/tmp/lx/raw/bgri2021_aml.geojson'))
F=[json.load(open('/tmp/lx/raw/'+x))['features'] for x in ('../fr1.json','../fr2.json')]
NM={str(f['attributes']['Dicofre']).zfill(6):f['attributes'] for L in F for f in L}
CC={'1105':'Cascais','1106':'Lisbon','1107':'Loures','1109':'Mafra','1110':'Oeiras','1111':'Sintra','1114':'Vila Franca de Xira','1115':'Amadora','1116':'Odivelas',
'1502':'Alcochete','1503':'Almada','1504':'Barreiro','1506':'Moita','1507':'Montijo','1508':'Palmela','1510':'Seixal','1511':'Sesimbra','1512':'Setúbal'}
CCPT=dict(CC,**{'1106':'Lisboa'})
G=collections.defaultdict(list);V=collections.defaultdict(collections.Counter);pts=[]
KEYS=['N_INDIVIDUOS','N_INDIVIDUOS_0_14','N_INDIVIDUOS_15_24','N_INDIVIDUOS_25_64','N_INDIVIDUOS_65_OU_MAIS','N_IND_ENSINO_SEC_OU_POS_SEC_CO','N_IND_ENSINO_SUPERIOR_COMPLETO',
 'N_EDIFICIOS_CLASSICOS','N_EDIFICIOS_CONSTR_2011_2021','N_EDIFICIOS_COM_NECESSIDADES_R','N_RHABITUAL_ARRENDADOS','N_ALOJAMENTOS_FAM_CLASS_RHABIT','N_IND_EMPREGADOS']
for f in d['features']:
    p=f['properties'];fr=p['DTMNFR21']
    try: g=shape(f['geometry']).buffer(0)
    except Exception: continue
    G[fr].append(g)
    for k in KEYS: V[fr][k]+=p[k] or 0
    if (p['N_INDIVIDUOS'] or 0)>0:
        rp=g.representative_point();pts.append([round(rp.y,6),round(rp.x,6),p['N_INDIVIDUOS'],fr,round(g.area*1e4*111*111*0.78,3)])
def short(n):
    n=re.sub(r'^União das freguesias d[aeo]s? ','',n)
    return n
A=[]
for fr,gs in G.items():
    g=unary_union(gs).buffer(0.00003).buffer(-0.00003)
    v=V[fr];pop=v['N_INDIVIDUOS'];p15=pop-v['N_INDIVIDUOS_0_14']
    nm=NM[fr]['Description']
    A.append(dict(id=fr,name=short(nm),full=nm,b=CC[fr[:4]],bpt=CCPT[fr[:4]],dcode=fr[:4],pop=pop,
      u15=100*v['N_INDIVIDUOS_0_14']/pop if pop else None,o65=100*v['N_INDIVIDUOS_65_OU_MAIS']/pop if pop else None,
      nosec=100*(p15-v['N_IND_ENSINO_SEC_OU_POS_SEC_CO']-v['N_IND_ENSINO_SUPERIOR_COMPLETO'])/p15 if p15 else None,
      deg=100*v['N_IND_ENSINO_SUPERIOR_COMPLETO']/p15 if p15 else None,
      newb=100*v['N_EDIFICIOS_CONSTR_2011_2021']/v['N_EDIFICIOS_CLASSICOS'] if v['N_EDIFICIOS_CLASSICOS'] else None,
      rep=100*v['N_EDIFICIOS_COM_NECESSIDADES_R']/v['N_EDIFICIOS_CLASSICOS'] if v['N_EDIFICIOS_CLASSICOS'] else None,
      rent=100*v['N_RHABITUAL_ARRENDADOS']/v['N_ALOJAMENTOS_FAM_CLASS_RHABIT'] if v['N_ALOJAMENTOS_FAM_CLASS_RHABIT'] else None,
      geom=g.wkt))
A.sort(key=lambda a:a['id'])
json.dump(A,open('/tmp/lx/areas.json','w'),ensure_ascii=False)
json.dump(pts,open('/tmp/lx/respts.json','w'))
print(len(A),sum(a['pop'] for a in A),len(pts))
import statistics
for k in ['nosec','deg','newb','rep','rent','u15','o65']: 
    xs=[a[k] for a in A if a[k] is not None];print(k,round(min(xs),1),round(statistics.median(xs),1),round(max(xs),1))
print(sorted(A,key=lambda a:a['pop'])[:3][0]['name'],min(a['pop'] for a in A),max(a['pop'] for a in A))
print([a['name'] for a in A if len(a['name'])>40])
