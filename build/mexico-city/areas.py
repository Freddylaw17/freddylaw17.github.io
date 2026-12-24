# AGEB areas for Mexico City (CDMX, 16 alcaldías): geometry (WGS84), Census 2020 + 2010 figures, colonia-based names.
import shapefile,csv,collections,pickle,re,unicodedata
from pyproj import Transformer
from shapely.geometry import shape,Point
from shapely.ops import transform
R='/tmp/mx/raw/';W='/tmp/mx/work/'
MG=R+'mg09/conjunto_de_datos/'
tr=Transformer.from_crs(open(MG+'09a.prj').read(),'EPSG:4326',always_xy=True)
def geo(s): return transform(tr.transform,shape(s.__geo_interface__)).buffer(0)
MUN={r.record['CVE_MUN']:r.record['NOMGEO'] for r in shapefile.Reader(MG+'09mun',encoding='latin1').iterShapeRecords()}
areas=[]
for sr in shapefile.Reader(MG+'09a',encoding='latin1').iterShapeRecords():
    r=sr.record; areas.append(dict(id=r['CVEGEO'],mun=r['CVE_MUN'],loc=r['CVE_LOC'],ageb=r['CVE_AGEB'],rural=False,geom=geo(sr.shape)))
for sr in shapefile.Reader(MG+'09ar',encoding='latin1').iterShapeRecords():
    r=sr.record; areas.append(dict(id=r['CVEGEO'],mun=r['CVE_MUN'],loc='',ageb=r['CVE_AGEB'],rural=True,geom=geo(sr.shape)))
V=['POBTOT','POB0_14','POB65_MAS','PCATOLICA','PRO_CRIEVA','POTRAS_REL','PSIN_RELIG','GRAPROES','PSINDER','PNACOE','PHOG_IND','P_15YMAS','VIVPAR_HAB','VPH_PISOTI','VPH_1DOR','VPH_NDACMM','P3YM_HLI','POCUPADA','PEA','TVIVPARHAB','VPH_INTER','PCON_DISC']
def num(x):
    try: return float(x)
    except: return None
ag={}
for r in csv.DictReader(open(R+'ageb09/ageb_mza_urbana_09_cpv2020/conjunto_de_datos/conjunto_de_datos_ageb_urbana_09_cpv2020.csv',encoding='utf-8-sig')):
    if r['MZA']=='000' and r['AGEB']!='0000' and r['LOC']!='0000':
        ag['09'+r['MUN']+r['LOC']+r['AGEB']]={k:num(r.get(k)) for k in V}
ag10={}
for r in csv.DictReader(open(R+'resageburb_09_2010_csv/resultados_ageb_urbana_09_cpv2010/conjunto_de_datos/resultados_ageb_urbana_09_cpv2010.csv',encoding='latin1')):
    if r['mza']=='000' and r['ageb']!='0000' and r['loc']!='0000':
        ag10['09'+r['mun']+r['loc']+r['ageb']]=num(r['pobtot'])
# rural localities -> rural AGEB via point layer
lpr={}
for r in shapefile.Reader(MG+'09lpr',encoding='latin1').iterRecords(): lpr[r['CVE_MUN']+r['CVE_LOC']]=r['CVE_AGEB']
it=collections.defaultdict(lambda:collections.defaultdict(float)); itn=collections.defaultdict(int)
for r in csv.DictReader(open(R+'iter_09_cpv2020_csv/iter_09_cpv2020/conjunto_de_datos/conjunto_de_datos_iter_09CSV20.csv',encoding='utf-8-sig')):
    k=r['MUN']+r['LOC']
    if r['LOC'] in('0000','9998','9999') or k not in lpr: continue
    a='09'+r['MUN']+lpr[k]
    for v in V:
        x=num(r.get(v))
        if x is not None and v!='GRAPROES': it[a][v]+=x
    itn[a]+=1
miss=0
for a in areas:
    if a['rural']:
        d=dict(it.get(a['id'],{})); a['c']={k:d.get(k) for k in V}; a['c']['POBTOT']=d.get('POBTOT',0)
    else:
        a['c']=ag.get(a['id']) or {k:None for k in V}
        if a['id'] not in ag: miss+=1; a['c']['POBTOT']=0
    a['p10']=ag10.get(a['id'])
print('areas',len(areas),'urban w/o census',miss,'pop',sum(a['c']['POBTOT'] or 0 for a in areas))
# names: most common DENUE colonia (asentamiento) in the AGEB
def tc(s):
    s=s.strip().title()
    for w in ['De','Del','La','Las','Los','El','Y','En']: s=re.sub(r'\b%s\b'%w,w.lower(),s)
    return s[0].upper()+s[1:] if s else s
cnt=collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(R+'denue_09/conjunto_de_datos/denue_inegi_09_.csv',encoding='latin1')):
    if r['NOMB_ASENT'].strip(): cnt['09'+r['CVE_MUN']+r['CVE_LOC']+r['CVE_AGEB']][(r['TIPO_ASENT'].strip(),r['NOMB_ASENT'].strip())]+=1
TA={'COLONIA':'','BARRIO':'Barrio ','PUEBLO':'Pueblo ','FRACCIONAMIENTO':'','UNIDAD HABITACIONAL':'U.H. ','CONJUNTO HABITACIONAL':'','AMPLIACION':'','EJIDO':'Ejido ','RANCHERIA':''}
for a in areas:
    c=cnt.get(a['id'])
    if c:
        (t,n),_=c.most_common(1)[0]; nm=tc(n)
        if t=='UNIDAD HABITACIONAL' and not nm.lower().startswith(('u.h','unidad')): nm='U.H. '+nm
        elif t in('BARRIO','PUEBLO') and not nm.lower().startswith(t.lower()): nm=t.title()+' '+nm
        a['n']=nm
    else: a['n']=None
    a['b']=MUN[a['mun']]
# fill missing names with nearest named AGEB in same alcaldía, else locality/alcaldía
named=[a for a in areas if a['n']]
for a in areas:
    if not a['n']:
        c=a['geom'].representative_point()
        best=min((x for x in named if x['mun']==a['mun']),key=lambda x:x['geom'].distance(c))
        a['n']=('Rural area near '+best['n']) if a['rural'] else best['n']
        a['nfill']=1
# duplicate names: number them
dup=collections.Counter((a['b'],a['n']) for a in areas); seen=collections.Counter()
for a in sorted(areas,key=lambda a:a['id']):
    k=(a['b'],a['n'])
    if dup[k]>1: seen[k]+=1; a['n']=f"{a['n']} {seen[k]}"
pickle.dump(dict(areas=areas,MUN=MUN),open(W+'areas.pkl','wb'))
print(collections.Counter(a['b'] for a in areas))
print([a['n'] for a in areas[:12]])
