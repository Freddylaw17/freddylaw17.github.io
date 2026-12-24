# Area figures: population, growth, age, foreign nationals, need (Swiss social assistance rate / French poverty rate)
import json,pickle,csv,openpyxl,re,unicodedata,math
U=pickle.load(open('/tmp/gva/units.pkl','rb'))
def norm(s):
    x=re.sub(r'[^a-z]','',unicodedata.normalize('NFD',s.lower()).encode('ascii','ignore').decode())
    return {'saintgervaischantepoulet':'stgervaischantepoulet','saintjeanaire':'stjeanaire','laclusephilosophes':'clusephilosophes'}.get(x,x)
# --- Swiss communes: BFS STATPOP (json-stat2)
d=json.load(open('/tmp/gva/data/ch_pop.json'))
dims=d['id']; size=d['size']; val=d['value']
cats={k:list(d['dimension'][k]['category']['index'].keys()) if isinstance(d['dimension'][k]['category']['index'],dict) else d['dimension'][k]['category']['index'] for k in dims}
lab={k:d['dimension'][k]['category']['label'] for k in dims}
def get(**sel):
    idx=0
    for k,n in zip(dims,size):
        idx=idx*n+cats[k].index(sel[k])
    return val[idx]
gk=[k for k in dims if 'Gemeinde' in k][0]; nk=[k for k in dims if 'Staats' in k][0]; ak='Alter'
CH={}
for c in cats[gk]:
    def P(y,nat='-99999',ages=None):
        ages=ages or ['-99999']
        return sum(get(**{'Jahr':y,gk:c,'Bevölkerungstyp':'1',nk:nat,'Geschlecht':'-99999',ak:a}) or 0 for a in ages)
    CH[c]=dict(name=lab[gk][c].split(' ',1)[1].strip() if ' ' in lab[gk][c] else lab[gk][c],pop=P('2025'),pop15=P('2015'),frn=P('2025','2'),
        u15=P('2025',ages=[str(a) for a in range(15)]),o65=P('2025',ages=[a for a in cats[ak] if a!='-99999' and int(re.sub(r'\D','',lab[ak][a]) or 0)>=65]))
    CH[c]['name']=re.sub(r'^\.*\d+\s*','',lab[gk][c]).strip()
# social assistance 2019 (BFS regional portraits 2021)
wb=openpyxl.load_workbook('/tmp/gva/dl/portraits2021.xlsx',read_only=True); ws=wb[wb.sheetnames[0]]
SA={}
for r in ws.iter_rows(values_only=True):
    if isinstance(r[0],int): SA[r[0]]=r[32] if isinstance(r[32],(int,float)) else None
# --- Geneva city sectors (OCSTAT)
def sheetrows(f,sh): 
    wb=openpyxl.load_workbook('/tmp/gva/dl/'+f,read_only=True); return list(wb[sh].iter_rows(values_only=True))
SEC={}
for r in sheetrows('T_01_01_10_03.xlsx','2013-....'):
    if r[0] and isinstance(r[1],int): SEC[norm(r[0])]=dict(pop=r[13],pop15=r[3])
age=sheetrows('T_01_01_14_04.xlsx','2025'); org=sheetrows('T_01_01_14_01.xlsx','2025')
hdr=age[10]
for r in age:
    if r[0] and r[0].startswith('  ') and not r[0].startswith('    ') and norm(r[0]) in SEC:
        v=[x if isinstance(x,(int,float)) else 0 for x in r[1:len(hdr)-1]]
        tot=r[len(hdr)-1]
        lab2=[str(h) for h in hdr[1:len(hdr)-1]]
        u15=sum(v[i] for i,h in enumerate(lab2) if h.replace(' ','') in ('0-4','5-9','10-14'))
        o65=sum(v[i] for i,h in enumerate(lab2) if re.match(r'(6[5-9]|[7-9]\d|1\d\d)',h.strip()) )
        SEC[norm(r[0])].update(u15=u15,o65=o65,agetot=tot)
for r in org:
    if r[0] and r[0].startswith('  ') and not r[0].startswith('    ') and norm(r[0]) in SEC:
        SEC[norm(r[0])]['frn']=r[7]
# --- France: INSEE
FR={}
with open('/tmp/gva/dl/base-cc-evol-struct-pop-2022.CSV',encoding='utf-8') as f:
    rd=csv.DictReader(f,delimiter=';')
    want={u['insee'] for u in U if u['country']=='FR'}
    for r in rd:
        if r['CODGEO'] in want:
            fl=lambda k: float(r[k].replace(',','.')) if r.get(k) not in (None,'','s') else None
            FR[r['CODGEO']]=dict(pop=fl('P22_POP'),pop11=fl('P11_POP'),pop16=fl('P16_POP'),u15=fl('P22_POP0014'),o65=(fl('P22_POP6074') or 0)+(fl('P22_POP7589') or 0)+(fl('P22_POP90P') or 0)-0)
# 65+: base has 60-74 band; use H65P+F65P instead
with open('/tmp/gva/dl/base-cc-evol-struct-pop-2022.CSV',encoding='utf-8') as f:
    for r in csv.DictReader(f,delimiter=';'):
        if r['CODGEO'] in FR:
            FR[r['CODGEO']]['o65']=float(r['P22_H65P'].replace(',','.'))+float(r['P22_F65P'].replace(',','.'))
POV={};MED={}
for r in csv.DictReader(open('/tmp/gva/dl/FILO2021_DISP_PAUVRES_COM.csv'),delimiter=';'):
    if r['CODGEO'] in FR and r['TP6021'] not in ('s',''): POV[r['CODGEO']]=float(r['TP6021'].replace(',','.'))
for r in csv.DictReader(open('/tmp/gva/dl/FILO2021_DISP_COM.csv'),delimiter=';'):
    if r['CODGEO'] in FR and r['Q221'] not in ('s',''): MED[r['CODGEO']]=float(r['Q221'].replace(',','.'))
A=[]
for u in U:
    a=dict(id=u['id'],country=u['country'])
    if u['kind']=='sector':
        s=SEC[norm(u['name'])]; a.update(name=u['name'],commune='Genève',area='Ville de Genève',pop=s['pop'],chg=100*((s['pop']/s['pop15'])**(1/10)-1),
            u15=100*s['u15']/s['agetot'],o65=100*s['o65']/s['agetot'],frn=100*s['frn']/s['pop'],need=SA.get(6621),needsrc='city')
    elif u['country']=='CH':
        c=CH['%04d'%u['ofs']]; a.update(name=c['name'],commune=c['name'],area='Canton de Genève' if u['canton']=='GE' else 'District de Nyon (VD)',pop=c['pop'],chg=100*((c['pop']/c['pop15'])**(1/10)-1) if c['pop15'] else None,
            u15=100*c['u15']/c['pop'],o65=100*c['o65']/c['pop'],frn=100*c['frn']/c['pop'],need=SA.get(u['ofs']),needsrc='commune')
    else:
        f=FR[u['insee']]; a.update(name=u['name'],commune=u['name'],area={'01':'Ain','74':'Haute-Savoie'}[u['dep']],epci=u['epci'],pop=f['pop'],chg=100*((f['pop']/f['pop11'])**(1/11)-1),
            u15=100*f['u15']/f['pop'],o65=100*f['o65']/f['pop'],frn=None,need=POV.get(u['insee']),inc=MED.get(u['insee']),needsrc='commune' if u['insee'] in POV else None)
    a['km2']=None
    A.append(a)
# within-country percentile of need (missing -> median of its country, flagged)
import statistics
for ctry in ('CH','FR'):
    xs=sorted(a['need'] for a in A if a['country']==ctry and a['need'] is not None)
    for a in A:
        if a['country']!=ctry: continue
        if a['need'] is None: a['needp']=None
        else: a['needp']=100*sum(1 for x in xs if x<a['need'])/len(xs)
json.dump(A,open('/tmp/gva/areas.json','w'),ensure_ascii=False,indent=0)
tp=sum(a['pop'] for a in A); print('units',len(A),'pop',round(tp),'CH',round(sum(a['pop'] for a in A if a['country']=='CH')),'FR',round(sum(a['pop'] for a in A if a['country']=='FR')))
print('missing need',sum(1 for a in A if a['need'] is None),[a['name'] for a in A if a['need'] is None][:20])
print([ (a['name'],round(a['pop']),round(a['chg'],2),round(a['u15'],1),round(a['o65'],1),a['need']) for a in A[:3]])
