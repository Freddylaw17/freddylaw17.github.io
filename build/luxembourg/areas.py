# 123 areas: 99 communes + the 24 quartiers of the City of Luxembourg, with residents and indicators.
import json,csv,re,unicodedata,collections
from shapely.geometry import shape
O='/tmp/lx/raw/'
def nz(s): s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower();return re.sub(r'[^a-z0-9]','',s.replace('ue','u'))
def rd(f,enc='utf-8-sig'): return list(csv.DictReader(open(O+f,encoding=enc)))
L=json.load(open(O+'limadmin.geojson'))
CAN={f['properties']['CANTON']:shape(f['geometry']).buffer(0) for f in L['cantons']['features']}
COM={f['properties']['COMMUNE']:dict(g=shape(f['geometry']).buffer(0),can=f['properties']['CANTON'],lau=f['properties']['LAU2']) for f in L['communes']['features']}
NAME={nz(k):k for k in COM};NAME[nz('Redange')]='Redange/Attert';NAME[nz('Redange-sur-Attert')]='Redange/Attert'
def key(lbl):
    n=lbl.split(': ',1)[1] if ': ' in lbl else lbl
    return NAME.get(nz(n))
# STATEC population 1 January
POP=collections.defaultdict(dict)
for x in rd('DF_X021.csv'):
    k=key(x['CANTON: Canton'])
    if k and x['OBS_VALUE'] and not x['CANTON: Canton'].startswith('C'): POP[k][int(x['TIME_PERIOD: Time period'])]=float(x['OBS_VALUE'])
assert len(POP)==100,len(POP)
# unemployment 2025 and median salary
UN={};
for x in rd('DF_X026.csv'):
    if x['VARIABLE: Variable'].startswith('C6') and x['TIME_PERIOD: Time period']=='2025':
        k=key(x['SPECIFICATION: Specification'])
        if k and x['OBS_VALUE']: UN[k]=float(x['OBS_VALUE'])
SAL={}
for x in rd('DF_C1600.csv'):
    if x['INDICATOR: Indicator'].startswith('M030') and x['TIME_PERIOD: Time period']=='2025':
        k=key(x['MUNICIPALITY: Municipality'])
        if k and x['OBS_VALUE']: SAL[k]=float(x['OBS_VALUE'])
print('unemployment',len(UN),'salary',len(SAL))
# census 2021: citizenship and country of birth
def cen(f,dim):
    D=collections.defaultdict(dict)
    for x in rd(f):
        if x['SEX: Sex']!='_T: Total': continue
        n=x['GEO: Geographic level'].split(': ',1)[-1];k=key(n) or {'Redange-sur-Attert':'Redange/Attert','Grosbous':'Groussbus-Wal','Wahl':'Groussbus-Wal','Bous':'Bous-Waldbredimus','Waldbredimus':'Bous-Waldbredimus'}.get(n)
        if k and len(x['GEO: Geographic level'].split(':')[0])==9: c=x[dim].split(':')[0];D[k][c]=D[k].get(c,0)+float(x['OBS_VALUE'] or 0)
    return D
CIT=cen('DSD_CENSUS_GROUP7_10@DF_B1625.csv','CITIZEN: Citizenship');BIR=cen('DSD_CENSUS_GROUP7_10@DF_B1626.csv','C_BIRTH: Country of birth')
print('census',len(CIT),len(BIR),[k for k in COM if k not in CIT])
# RNPP age by commune (1 October 2026)
AGE=collections.defaultdict(lambda:[0,0,0])
for x in rd('age.csv','latin-1'):
    k=NAME.get(nz(x['COMMUNE_NOM']))
    if not k: print('age?',x['COMMUNE_NOM']);continue
    v={c:int(x[c] or 0) for c in x if c.startswith('AGE')};t=sum(v.values())
    AGE[k][0]+=t;AGE[k][1]+=v['AGE00_05']+v['AGE05_10']+v['AGE10_15'];AGE[k][2]+=sum(n for c,n in v.items() if int(re.findall(r'\d+',c)[0])>=65)
# City of Luxembourg quartiers from the city's population files
Q=json.load(open(O+'quart.geojson'))['features']
QN={nz(f['properties']['FK_QUART_NAME']):f['properties']['FK_QUART_NAME'] for f in Q}
def qk(s):
    k=nz(s.replace('VILLE-HAUTE','Ville Haute'))
    return QN.get(k) or next((v for kk,v in QN.items() if kk.startswith(k[:6])),None)
def vdl(f,enc):
    R=collections.defaultdict(lambda:dict(n=0,u15=0,o65=0,lux=0,eu=0))
    EU={'B','BG','CZ','DK','D','EST','IRL','GR','E','F','HR','I','CY','LV','LT','H','M','NL','A','PL','P','RO','SLO','SK','FIN','S'}
    for x in csv.reader(open(O+f,encoding=enc),delimiter=';'):
        if x[0].startswith(('Age','\ufeffAge')): continue
        q=qk(x[3]);
        if not q: print('q?',x[3]);continue
        a=int(x[0]);nat=[n.strip() for n in x[2].split(',')];r=R[q]
        r['n']+=1;r['u15']+=a<15;r['o65']+=a>=65;r['lux']+='L' in nat;r['eu']+=('L' not in nat) and any(n in EU for n in nat)
    return R
V25=vdl('vdl25.csv','utf-8-sig');V21=vdl('vdl21.csv','latin-1');V16=vdl('vdl16.csv','latin-1')
print('vdl',sum(r['n'] for r in V25.values()),len(V25),len(V16),len(V21))
LUX=POP['Luxembourg'];A=[]
for f in Q:
    q=f['properties']['FK_QUART_NAME'];g=shape(f['geometry']).buffer(0)
    p26=V25[q]['n']*LUX[2026]/sum(r['n'] for r in V25.values());p16=V16[q]['n']*LUX[2016]/sum(r['n'] for r in V16.values())
    c=V21[q]
    A.append(dict(id='Q'+nz(q)[:10].upper(),name=q,com='Luxembourg',can='Luxembourg',g=g,pop=p26,p16=p16,u15=100*V25[q]['u15']/V25[q]['n'],o65=100*V25[q]['o65']/V25[q]['n'],
        foreign=100*(1-c['lux']/c['n']),noneu=100*(c['n']-c['lux']-c['eu'])/c['n'],born=None,un=None,sal=None,city=1))
CITY=dict(born=100*BIR['Luxembourg']['FOR']/BIR['Luxembourg']['_T'],un=UN['Luxembourg'],sal=SAL.get('Luxembourg'))
for k,v in COM.items():
    if k=='Luxembourg': continue
    ag=AGE[k];ci=CIT[k];b=BIR[k]
    A.append(dict(id='C'+v['lau'],name=k,com=k,can=v['can'],g=v['g'],pop=POP[k][2026],p16=POP[k][2016],u15=100*ag[1]/ag[0],o65=100*ag[2]/ag[0],
        foreign=100*ci['FOR']/ci['_T'],noneu=100*ci['NEU']/ci['_T'],born=100*b['FOR']/b['_T'],un=UN.get(k),sal=SAL.get(k),city=0))
for a in A:
    a['chg']=100*((a['pop']/a['p16'])**(1/10)-1)
    if a['city']:
        for f in ('born','un','sal'): a[f]=CITY[f]
    a['geom']=a.pop('g').wkt
tot=sum(a['pop'] for a in A);print(len(A),'residents',round(tot),'STATEC',sum(POP[k][2026] for k in POP))
json.dump(A,open('/tmp/lx/areas.json','w'),ensure_ascii=False)
json.dump({k:dict(geom=v.wkt) for k,v in CAN.items()},open('/tmp/lx/cantons.json','w'))
for a in sorted(A,key=lambda a:-a['pop'])[:6]: print(a['name'],round(a['pop']),round(a['chg'],2),round(a['u15'],1),round(a['foreign'],1),a['un'],a['sal'])
print([a['name'] for a in A if a['un'] is None or a['sal'] is None])
