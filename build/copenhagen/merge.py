# merge source records into congregations, drop excluded and institutional entries, set family + denomination with evidence
import json,re,math,collections,sys
sys.path.insert(0,'/tmp/cp/build')
from geo import fold
W='/tmp/cp/';R=json.load(open(W+'recs0.json'))
WD=[]
for d in json.load(open(W+'raw/wd.json'))['results']['bindings']:
    lo,la=map(float,d['c']['value'][6:-1].split());WD.append((d['i']['value'].split('/')[-1],d['l']['value'],la,lo,d.get('denL',{}).get('value','')))
def dist(a,b): return math.hypot((a[0]-b[0])*111200,(a[1]-b[1])*111320*0.5634)
STOP=set('kirke kirken kirkes kirkens menighed menigheden menigheds menighedsfaellesskab church copenhagen kobenhavn kobenhavns kbh international internationale sankt skt st the of and i af og for den det de in denmark danmark dansk danske christian kristne kristen kristent sogn frikirke frikirken centre center centr ministry ministries baptistmenighed'.split())
def toks(s): return {t for t in re.sub(r'[^0-9a-z ]',' ',fold(s)).split() if len(t)>2 and t not in STOP}
EXCL=[(r"jehova|rigssal",'Jehovah’s Witnesses (not Trinitarian)'),(r"sidste dages hellige|templet i k",'Latter-day Saints (not Trinitarian)'),
 (r"brunstad",'Brunstad Christian Church (non-mainstream)'),(r"kristensamfundet",'The Christian Community (anthroposophical, not mainstream)'),
 (r"katolsk[- ]apostoli?sk",'Catholic Apostolic Church (no services held for decades)'),(r"^jesu kristi kirke$",'name could not be confirmed as a mainstream church (could be a Latter-day Saints chapel)')]
INST=[(r"slotskirke",'palace chapel'),(r"hospital|rigshospital",'hospital church'),(r"fængsel",'prison church'),(r"ordenssamfund|benediktiner",'religious order house, not a parish'),
 (r"^københavns indre mission$",'mission association hall, not a congregation'),(r"dansk teltmission",'registered at a private flat; no public meeting place found'),
 (r"menigheden af den hellige fyrste alexander nevskij",'registered at a private address (same congregation meets at Tranehavevej 21)'),
 (r"eurolife",'registered at a private flat; no public meeting place found'),(r"bykirken vejle",'outside the area (Vejle)'),(r"^hillsong denmark$",'national office address; the Copenhagen congregation meets at Falkonér Allé 9')]
# Church of Denmark parish churches missing from OpenStreetMap as places of worship (each parish should have one): Wikidata or sogn.dk
from geo import geocode
MAN=[('Hyltebjerg Kirke',55.6836,12.4832,'','wd','Q12317628'),('Sjælør Kirke',55.6467,12.5281,'','wd','Q12335464'),('Blågårds Kirke',55.6869,12.5578,'','wd','Q12303882'),
     ('Strandmarkskirken',None,None,'Strandmarksvej 38, 2650 Hvidovre','web','')]
for n,la,lo,a,src,q in MAN:
    if la is None: (la,lo),_=geocode(a)
    R.append(dict(src=src,ids=[src+n.replace(' ','')],n=n,la=la,lo=lo,a=a,den='lutheran',w='',lt=[],wd=q))
GROUP=re.compile(r'sproggruppe|sprogfællesskab|latinofællesskab|filippinsk katolsk menighed',re.I)
drop=[];keep=[];groups=[]
for r in R:
    n=r['n'] or ''
    if not n: drop.append(('(no name)',r['src'],'OpenStreetMap church building with no name; likely part of a named church nearby'));continue
    why=next((w for rx,w in EXCL if re.search(rx,n,re.I)),None) or ('Jehovah’s Witnesses (not Trinitarian)' if r.get('den')=='jehovahs_witness' else 'Latter-day Saints (not Trinitarian)' if r.get('den')=='mormon' else None)
    if why: drop.append((n,r['src'],why));continue
    why=next((w for rx,w in INST if re.search(rx,n,re.I)),None)
    if why: drop.append((n,r['src'],why));continue
    if r['src']=='mm' and GROUP.search(n): groups.append(r);continue
    if r['src']=='reg' and r.get('priv'):
        r['a']=''  # registered at a flat or c/o address: never shown
    keep.append(r)
# ---- merge: same name tokens within 200 m, or listed aliases
ALIAS=[('Kristuskirken','First International Baptist Church'),('Korskirken','Korskirkens Baptistmenighed'),('Johanneskirken','Kaldæisk'),
 ('Den Engelske Kirke','St. Alban'),('Den Tyske Reformerte Kirke','Tysk Reformert Menighed'),('Den Tyske Reformerte Kirke','Den tysk-reformerte menighed'),
 ('Svenska Kyrkan','Svenska Gustafskyrkan'),('Svenska Kyrkan','Den svenske Kirke'),('Kong Haakons Kirke','Sjømannskirken'),('Kong Haakons Kirke','Den Norske Sjømannskirke'),('Sankt Petri Kirke','Tysk menighed'),
 ('Sankt Aleksander Nevskij Kirke','Alexander Nevsky Kirke'),('Sankt Aleksander Nevskij Kirke','ROCOR'),('Sankt Aleksander Nevskij Kirke','Græsk-ortodoks'),('Den Serbisk Ortodokse Kirke','Serbisk Ortodoks'),
 ('Sankt Maria & Sankt Markus Koptiske','Koptisk-Ortodoks'),('Jesus Centre For All Nations','Redeemed Christian Church of God - Jesus Centre'),('Jesus Centre For All Nations','Jesus Centre Copenhagen'),
 ('Adventkirken','Seventh-Day Adventist ICC'),('Adventistkirken København','Syvende Dags Adventistkirken København'),('Adventistkirken København','Cafékirken'),
 ('Højnæskirken','Kristent Fællesskab'),('Evangeliekirken','Evangelieforsamlingen'),('City Kirken','City Kirken Taastrup'),('Københavns Frikirke Valby','Copenhagen Community Church Banevolden'),
 ('Nordvestkirken','Luthersk Missionsforenings Frimenighed'),('Jerusalemskirken','Metodistkirken i København'),('Jerusalemskirken','Københavns Internationale Metodistkirke'),('Jerusalemskirken','International Congregation of United Methodist Church'),
 ('Copenhagen Community Church','Frikirken Nu'),('Sankt Andreas Kirke','Sankt Andreas og Sankt Therese'),('Sankt Therese Kirke','Sankt Andreas og Sankt Therese'),('Vor Frue Kirke','Vor Frue og Sankt Antoni'),('Sankt Antoni Kirke','Vor Frue og Sankt Antoni'),
 ('Sankt Ansgars Kirke','Sankt Ansgars Menighed'),('Jesu Hjerte Kirke','Jesu Hjerte Menighed'),('Sakramentskirken','Sakramentskirkens Menighed'),('Sankt Annæ Kirke','Sankt Annæ Menighed'),('Sankt Mariæ Kirke','Sankt Mariæ Menighed'),
 ('Sankt Knud Lavard Kirke','Sankt Knud Lavard Menighed'),('Sankt Nikolaj Kirke','Sankt Nikolaj Menighed'),('Sankt Pauls Kirke','Sankt Paul Menighed'),('Rumænsk-ortodoks menighed','Den Rumænsk Ortodokse menighed'),
 ('Kristnastova','Den Kristne Forsamling'),('København Vineyard','København Vineyard'),('Kristuskirken Baptistmenighed','Kristuskirkens Baptistmenighed'),('Lyngby Baptistkirke','Lyngby Baptistmenighed')]
def alias(a,b):
    na,nb=a['n'],b['n']
    for x,y in ALIAS:
        if (na.startswith(x) and nb.startswith(y)) or (nb.startswith(x) and na.startswith(y)) or (x in na and y in nb) or (x in nb and y in na): return True
    return False
C=[]
order={'osm':0,'reg':1,'fk':2,'vy':3,'mm':4,'wd':5,'web':5,'sogn':5}
for r in sorted(keep,key=lambda r:(bool(r.get('priv')),order[r['src']])):
    best=None
    for c in C:
        d=dist((c['la'],c['lo']),(r['la'],r['lo']))
        if d>400: continue
        ta,tb=toks(c['n']),toks(r['n'])
        if (alias(c,r) and d<400) or (ta and tb and (ta<=tb or tb<=ta or len(ta&tb)>=2) and d<250) or (fold(c['n'])==fold(r['n']) and d<400):
            if (r['src']!='osm' or c['src']!='osm') : best=c;break
    if best:
        best['ids']+=r['ids'];best['srcs']=sorted(set(best['srcs'])|{r['src']});best['names'].append(r['n'])
        for k in ('w','a','den','net','parent'):
            if not best.get(k) and r.get(k): best[k]=r[k]
        best['lt']=sorted(set(best['lt'])|set(r.get('lt',[])));best.setdefault('ret',[]);best['ret']+=r.get('ret',[])
    elif r.get('priv'):
        drop.append((r['n'],'reg','registered at a private flat or c/o address and no public meeting place found in other sources'))
    else:
        c=dict(r);c['srcs']=[r['src']];c['names']=[r['n']];c.setdefault('ret',[]);C.append(c)
# language groups -> host church (nearest within 120 m, prefer Catholic)
for g in groups:
    near=sorted(C,key=lambda c:dist((c['la'],c['lo']),(g['la'],g['lo'])))
    host=next((c for c in near[:6] if dist((c['la'],c['lo']),(g['la'],g['lo']))<150 and (('catholic' in g.get('ret',[]))==(c.get('den') in ('catholic','roman_catholic') or 'catholic' in c.get('ret',[]) or 'Katolske' in (c.get('parent') or '')))),None)
    if host is None: host=near[0] if dist((near[0]['la'],near[0]['lo']),(g['la'],g['lo']))<150 else None
    if host: host['lt']=sorted(set(host['lt'])|set(g['lt']));host.setdefault('groups',[]).append(g['n'])
    else: drop.append((g['n'],'mm','language group with no host church found'))
# Wikidata confirmation + denomination
for c in C:
    w=sorted(((dist((c['la'],c['lo']),(x[2],x[3])),x) for x in WD),key=lambda t:t[0])[:3]
    hit=next((x for d,x in w if d<150 and toks(x[1])&toks(' '.join(c['names']))),None)
    if hit: c['wd']=hit[0];c['wdden']=hit[4];c['srcs']=sorted(set(c['srcs'])|{'wd'})
json.dump(dict(cong=C,drop=drop),open(W+'churches_m.json','w'),ensure_ascii=False)
print('congregations',len(C),'dropped',len(drop),'groups',len(groups))
print(collections.Counter(len(c['srcs']) for c in C))
