# NIL areas: geometry (PGT 2030), residents by age/citizenship (Comune di Milano ds27, 2020 and 2025),
# one-person households (ds205, 2024), income (IRPEF 2024 by CAP -> NIL via address points), Municipio
import json,csv,collections,math,numpy as np,pickle
from shapely.geometry import shape,Point,mapping
from scipy.spatial import cKDTree
R='/tmp/mil/raw/';O='/tmp/mil/'
F=json.load(open(R+'nil.geojson'))['features']
A={}
for f in F:
    p=f['properties'];g=shape(f['geometry'])
    if g.bounds[0]>1000:  # web mercator -> wgs84
        from pyproj import Transformer
        T=Transformer.from_crs(3857,4326,always_xy=True)
        from shapely.ops import transform
        g=transform(lambda x,y,z=None:T.transform(x,y),g)
    A[str(p['ID_NIL'])]=dict(id=str(p['ID_NIL']),raw=p['NIL'],g=g)
print('nil',len(A),list(A.values())[0]['g'].bounds)
pop=collections.defaultdict(float);u15=collections.Counter();o65=collections.Counter();fr=collections.Counter();nm={}
for r in csv.DictReader(open(R+'ds27_pop_sto_quartiere.csv',encoding='utf-8-sig'),delimiter=';'):
    y=r['Anno']
    if y not in ('2020','2025'): continue
    i=r['IdNil'];v=float(r['Residenti']);pop[(y,i)]+=v
    if y=='2025':
        nm[i]=r['Nil'];a=int(r['Eta'].split()[0])
        if a<15: u15[i]+=v
        if a>=65: o65[i]+=v
        if r['Cittadinanza']!='Italia': fr[i]+=v
hh={}
for r in csv.DictReader(open(R+'ds205.csv',encoding='utf-8-sig'),delimiter=';'):
    if r['Anno']=='2024':
        f_=float(r['Famiglie registrate in anagrafe'] or 0);u=float(r['Famiglie unipersonali registrate in anagrafe'] or 0)
        if f_>0: hh[r['NIL']]=100*u/f_
# IRPEF by CAP
I=collections.defaultdict(dict)
for r in csv.DictReader(open(R+'irpef.csv',encoding='utf-8-sig'),delimiter=';'):
    try: I[r['CAP']][r['Redditi e variabili Irpef']]=float(r['Importi'].replace(',','.'))
    except: pass
low={};inc={}
for c,d in I.items():
    n=d.get('Numero contribuenti')
    if not n: continue
    lo=d.get('Reddito complessivo minore o uguale a zero euro - Frequenza',0)+d.get('Reddito complessivo da 0 a 10000 euro - Frequenza',0)
    low[c]=100*lo/n
    if d.get('Reddito complessivo - Frequenza'): inc[c]=(d['Reddito complessivo - Ammontare in euro']/d['Reddito complessivo - Frequenza'],d['Reddito complessivo - Frequenza'])
print('caps',len(low),sorted(low.items(),key=lambda x:-x[1])[:5])
# civici: residential address points with NIL + Municipio
civ=[];mun=collections.defaultdict(collections.Counter)
for r in csv.DictReader(open(R+'ds634_civici_coordinategeografiche_20261201_final.csv',encoding='utf-8-sig'),delimiter=';'):
    if r['STATOCIVICO']!='Applicato' or not r['ID_NIL'] or not r['LAT_WGS84']: continue
    la,lo=float(r['LAT_WGS84']),float(r['LONG_WGS84'])
    mun[r['ID_NIL']][r['MUNICIPIO']]+=1
    civ.append((la,lo,r['ID_NIL'],r['RESIDENZIALE']=='1',r['TIPO']+' '+r['DESCRITTIVO'].title() if False else '',r['NUMEROCOMPLETO'],r['TIPO'],r['DENOMINAZIONE']))
print('civici',len(civ),sum(c[3] for c in civ))
K=math.cos(math.radians(45.47))
ad=[a for a in json.load(open(O+'osm_addr.json')) if a[0][:3]=='201']
kt=cKDTree(np.array([[a[3]*111132,a[4]*111320*K] for a in ad]))
X=np.array([[c[0]*111132,c[1]*111320*K] for c in civ]);d,ix=kt.query(X)
cap=[ad[j][0] if dd<150 else None for dd,j in zip(d,ix)]
print('civici with CAP',sum(1 for c in cap if c))
nl=collections.defaultdict(list);ni=collections.defaultdict(list)
for c,cp in zip(civ,cap):
    if c[3] and cp in low: nl[c[2]].append(low[cp])
    if c[3] and cp in inc: ni[c[2]].append(inc[cp][0])
# residents points: NIL residents spread evenly over its residential address points
grid=[]
rc=collections.Counter(c[2] for c in civ if c[3])
for c in civ:
    if c[3]: grid.append((c[0],c[1],pop[('2025',c[2])]/rc[c[2]],c[2]))
pickle.dump(grid,open(O+'grid.pkl','wb'))
MN={'1':'Municipio 1','2':'Municipio 2','3':'Municipio 3','4':'Municipio 4','5':'Municipio 5','6':'Municipio 6','7':'Municipio 7','8':'Municipio 8','9':'Municipio 9'}
def title(s):
    s=s.replace('’',"'")
    w=[]
    for t in s.split(' '):
        if t.upper() in ('Q.RE','Q.RE.'): w.append('Q.re');continue
        if t in ('-',): w.append(t);continue
        w.append(t.capitalize() if not t.startswith("CA'") else "Ca'")
    out=' '.join(w)
    for a,b in ((' Di ',' di '),(' Del ',' del '),(' Della ',' della '),(' Dei ',' dei '),(' Degli ',' degli '),(' Sul ',' sul '),(' Al ',' al '),(' E ',' e '),('S. ','S. '),("Ca' Granda","Ca' Granda"),('D\'',"d'")):
        out=out.replace(a,b)
    return out
OUT=[]
for i,a in A.items():
    p25=pop[('2025',i)];p20=pop[('2020',i)]
    chg=(100*((p25/p20)**(1/5)-1)) if p20>=100 and p25>=100 else None
    m=mun[i].most_common(1)[0][0] if mun[i] else None
    OUT.append(dict(id=i,name=nm.get(i) or title(a['raw']),b=MN.get(m,'Municipio ?'),mc=int(m) if m else 0,pop=int(p25),chg=chg,
        u15=100*u15[i]/p25 if p25 else None,o65=100*o65[i]/p25 if p25 else None,abroad=100*fr[i]/p25 if p25 else None,
        need=(float(np.mean(nl[i])) if nl[i] else None),inc=(float(np.mean(ni[i])) if ni[i] else None),one=hh.get(i) if i in hh else None,geom=a['g'].wkt))
missing=[o['name'] for o in OUT if o['need'] is None and o['pop']>=100]
print('no need',missing)
# ds205 NIL key may be the number
if not any(o['one'] for o in OUT): print('one-person households keyed differently',list(hh)[:5])
json.dump(OUT,open(O+'areas.json','w'),ensure_ascii=False)
print('pop',sum(o['pop'] for o in OUT),'areas',len(OUT),collections.Counter(o['b'] for o in OUT))
for o in sorted(OUT,key=lambda o:-(o['need'] or 0))[:6]: print(o['name'],o['pop'],round(o['need'] or 0,1),o['chg'],o['one'])
