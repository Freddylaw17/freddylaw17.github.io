# Madrid: 131 barrios (OSM admin_level 10 matched to the city's indicators panel), census sections (INE) for
# within-barrio population and income-poverty share (INE ADRH 2024).
import json,re,unicodedata,collections,pickle,numpy as np,pandas as pd,shapefile
from shapely import wkb
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
from shapely.ops import transform as stf
from pyproj import Transformer
R='/tmp/mad/raw/';O='/tmp/mad/'
def nz(s): s=unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode().lower();return re.sub(r'[^a-z]','',s)
AL={'jeronimos':'losjeronimos','losangeles':'angeles','lasaguilas':'aguilas','concepcion':'laconcepcion','salvador':'elsalvador','lasacacias':'acacias'}
d=pd.read_csv(R+'acumulado.csv',sep=';',encoding='utf-8-sig',low_memory=False)
d['v']=pd.to_numeric(d['valor_indicador'].astype(str).str.replace('.','',regex=False).str.replace(',','.',regex=False),errors='coerce')
bar=d[d['cod_barrio'].notna()]
def ind(panel,name):
    x=bar[(bar['Periodo panel']==panel)&(bar['indicador_completo']==name)]
    return {int(r.cod_barrio):r.v for r in x.itertuples()}
meta=bar[bar['Periodo panel']==2026][['cod_distrito','distrito','cod_barrio','barrio']].drop_duplicates()
pop26=ind(2026,'Número habitantes');pop20=ind(2020,'Número habitantes')
u15=ind(2026,'Población de 0 a 14 años');o65=ind(2026,'Población de 65 años y más')
fx=ind(2026,'Personas con nacionalidad extranjera');fpop=ind(2026,'Personas con nacionalidad española')
inc=ind(2026,'Renta media disponible por persona');paro=ind(2026,'Tasa absoluta de paro registrado (febrero)')
print('dates',bar[(bar['Periodo panel']==2020)&(bar['indicador_completo']=='Número habitantes')]['fecha_indicador'].iloc[0],
      bar[(bar['Periodo panel']==2026)&(bar['indicador_completo']=='Número habitantes')]['fecha_indicador'].iloc[0])
A=json.load(open(O+'osm_admin.json'))
M=[wkb.loads(g,hex=True) for t,g in A if t.get('admin_level')=='8' and t.get('name')=='Madrid'][0]
B=[(t,wkb.loads(g,hex=True)) for t,g in A if t.get('admin_level')=='10']
B=[(t,g.buffer(0)) for t,g in B if M.buffer(0.001).contains(g.representative_point()) and 'Pozuelo' not in t['name']]
pk={nz(r.barrio):r for r in meta.itertuples()}
units=[]
for t,g in B:
    k=nz(t['name']);k=AL.get(k,k);r=pk[k]
    units.append(dict(id='%03d'%int(r.cod_barrio),code=int(r.cod_barrio),name=r.barrio,dist=r.distrito,dcode=int(r.cod_distrito),g=g))
assert len(units)==131 and len({u['id'] for u in units})==131
# sections
T=Transformer.from_crs(25830,4326,always_xy=True)
sf=shapefile.Reader(R+'secc25/SECC_CE_20250101.shp',encoding='latin1')
fl=[f[0] for f in sf.fields[1:]];print(fl)
S={}
for sr in sf.iterShapeRecords():
    r=dict(zip(fl,sr.record))
    if r['CUMUN']!='28079': continue
    S[r['CUSEC']]=stf(lambda x,y,z=None:T.transform(x,y),shape(sr.shape.__geo_interface__)).buffer(0)
print('sections',len(S))
def adrh(f,want,col=3):
    out={}
    for line in open(R+f,encoding='utf-8'):
        p=line.rstrip('\n').split(';')
        if not p[2] or p[-2]!='2024': continue
        if p[col]!=want: continue
        v=p[-1].replace('.','').replace(',','.')
        try: out[p[2][:10]]=float(v)
        except: pass
    return out
spop=adrh('adrh_31105_mad.csv','Población')
s60={}
for line in open(R+'adrh_31102_mad.csv',encoding='utf-8'):
    p=line.rstrip('\n').split(';')
    if p[2] and p[3]=='Total' and p[4].endswith('debajo 60% de la mediana') and p[5]=='2024':
        try: s60[p[2][:10]]=float(p[6].replace(',','.'))
        except: pass
print('adrh pop',len(spop),sum(spop.values()),'s60',len(s60),'match shapes',sum(k in S for k in spop))
# section -> barrio by representative point (largest overlap fallback)
UG=[u['g'] for u in units];TR=STRtree(UG)
sec_b={}
for k,g in S.items():
    c=TR.query(g.representative_point(),predicate='within')
    sec_b[k]=units[c[0]]['id'] if len(c) else units[int(TR.nearest(g.representative_point()))]['id']
# need = pop-weighted share below 60% of median
nd=collections.defaultdict(lambda:[0,0])
for k,b in sec_b.items():
    if k in s60 and k in spop: nd[b][0]+=s60[k]*spop[k];nd[b][1]+=spop[k]
# population points: spread each section's population over OSM address points inside it
ad=np.array([(x[3],x[4]) for x in json.load(open(O+'osm_addr.json'))])
from shapely import points as spoints
AP=spoints(ad[:,1],ad[:,0])
SK=list(S);STR=STRtree([S[k] for k in SK])
qi,gi=STR.query(AP,predicate='within')
by=collections.defaultdict(list)
for q,g in zip(qi,gi): by[SK[g]].append(q)
P=[];nopt=0
for k,g in S.items():
    v=spop.get(k)
    if v is None: continue
    ix=by.get(k,[])
    if not ix: c=g.representative_point();P.append((c.y,c.x,v,sec_b[k]));nopt+=1;continue
    for q in ix: P.append((ad[q,0],ad[q,1],v/len(ix),sec_b[k]))
print('pop points',len(P),'sections w/o address',nopt)
pickle.dump(P,open(O+'grid.pkl','wb'))
out=[]
for u in units:
    c=u['code'];p=pop26[c]
    chg=100*((p/pop20[c])**(1/6)-1) if pop20.get(c) else None
    out.append(dict(id=u['id'],name=u['name'],b=u['dist'],dcode=u['dcode'],pop=int(p),pop20=pop20.get(c),chg=chg,u15=100*u15[c]/p,o65=100*o65[c]/p,
        abroad=100*fx[c]/(fx[c]+fpop[c]),need=nd[u['id']][0]/nd[u['id']][1] if nd[u['id']][1] else None,inc=inc.get(c),paro=paro.get(c),geom=u['g'].wkt))
json.dump(out,open(O+'areas.json','w'))
tp=sum(a['pop'] for a in out);print('pop',tp)
for a in sorted(out,key=lambda a:a['pop'])[:5]: print(a['name'],a['pop'],a['chg'],a['need'],a['inc'],a['paro'])
x=[a['chg'] for a in out];print('chg',min(x),max(x));x=[a['need'] for a in out];print('need',min(x),max(x))
