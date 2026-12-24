import json,re,collections,numpy as np
from shapely import wkt
from shapely.geometry import mapping,Point,LineString,shape
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy.stats import spearmanr
A=json.load(open('/tmp/lx/areas.json'));AC=json.load(open('/tmp/lx/access.json'));C=json.load(open('/tmp/lx/churches0.json'));CAN=json.load(open('/tmp/lx/cantons.json'))
for a in A: a['g']=wkt.loads(a['geom'])
def pct(vals):
    v=np.array(vals,float);o=v.argsort();r=np.empty(len(v));r[o]=np.arange(len(v))
    for x in set(v.tolist()):
        m=v==x;r[m]=r[m].mean()
    return 100*r/(len(v)-1)
MINR=1000
R=[a for a in A if a['pop']>=MINR]
def parts(walk):
    ppc=[AC[walk][a['id']]['ppc'] if AC[walk][a['id']]['ppc'] is not None else 1e9 for a in R]
    return np.vstack([pct([a['un'] for a in R]),pct(ppc),pct([a['chg'] for a in R])]).T
Pm=parts('1200');score=Pm.mean(1)
def ranks(s): o=(-s).argsort(kind='stable');r=np.empty(len(s),int);r[o]=np.arange(1,len(s)+1);return r
rk=ranks(score);n=len(R);NR=n;K=round(0.15*n);top5=n/5
rng=np.random.default_rng(20261223);Wt=rng.dirichlet([1,1,1],1000)
RR=np.array([ranks(Pm@w) for w in Wt]);lo=np.percentile(RR,5,axis=0).round().astype(int);hi=np.percentile(RR,95,axis=0).round().astype(int);robust=(RR<=top5).mean(0)>=0.95
def cmp(s2): r2=ranks(s2);return [round(float(spearmanr(score,s2)[0]),3),int(len(set(np.where(rk<=K)[0])&set(np.where(r2<=K)[0])))]
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1))}
drop={'Without need':cmp(Pm[:,[1,2]].mean(1)),'Without residents per church':cmp(Pm[:,[0,2]].mean(1)),'Without growth':cmp(Pm[:,[0,1]].mean(1))}
GR={a['id']:i for i,a in enumerate(R)};print('ranked',n,'K',K,'robust',robust.sum(),sens,drop)
G=[a['g'] for a in A];TR=STRtree(G)
def unit(la,lo):
    p=Point(lo,la);c=TR.query(p,predicate='within')
    return A[c[0]]['id'] if len(c) else A[int(TR.nearest(p))]['id']
pts=collections.Counter()
for c in C: c['u']=unit(c['la'],c['lo']);pts[c['u']]+=1
def r2(x,d=2): return None if x is None else round(float(x),d)
CANF={'Luxembourg':'Luxembourg'}
NT=[]
for a in A:
    i=a['id'];ac=AC['1200'][i]
    m={'pop':[int(round(a['pop'])),None,1],'chg':[r2(a['chg']),None,1],'u15':[r2(a['u15']),None,1],'o65':[r2(a['o65']),None,1],
       'etr':[r2(a['foreign']),None,1],'pov':[r2(a['noneu']),None,1],'arr':[r2(a['born']),None,1],'sa':[r2(a['un']),None,1],'inc':[r2(a['sal'],0),None,1],
       'ch':[r2(1e4*pts[i]/a['pop'])],'ppc':[r2(ac['ppc'],0),None,1],'beyond':[r2(ac['beyond'],1),None,1],'gap':[None,None,1]}
    for k in m:
        while len(m[k])<3: m[k].append(None if len(m[k])==1 else 1)
    nm=a['name'] if not a['city'] else a['name']
    p=dict(id=i,n=nm,nf=nm,nn=nm,b=a['can'],bf=a['can'],bn=a['can'],r='Luxembourg',cm=a['com'],cy='LU',res=True,m=m,cc='',q=a['city'])
    if i in GR:
        j=GR[i];m['gap'][0]=r2(score[j],1);p['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in Pm[j]]];p['cc']='l' if robust[j] else ''
    NT.append({'type':'Feature','properties':p,'geometry':json.loads(json.dumps(mapping(a['g'].simplify(0.0001,preserve_topology=True))))})
def rnd(o):
    if isinstance(o,float): return round(o,5)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    return o
for f in NT: f['geometry']=rnd(f['geometry'])
BO=[]
for k,v in sorted(CAN.items()):
    g=wkt.loads(v['geom']).simplify(0.0003,preserve_topology=True);c=g.representative_point()
    BO.append({'type':'Feature','properties':{'n':k,'nf':k,'nn':k,'c':[round(c.y,4),round(c.x,4)]},'geometry':rnd(json.loads(json.dumps(mapping(g))))})
AREA=unary_union(G)
FAM=[('C','Catholic','Catholique','#b23a3a'),('O','Orthodox and Eastern','Orthodoxe et orientale','#8a6d1f'),('E','Anglican','Anglicane','#7d3c98'),
('U','Protestant Church of Luxembourg (united)','Église protestante du Luxembourg (unie)','#0f7c86'),('R','Reformed','Réformée','#1f5f8b'),('L','Lutheran','Luthérienne','#2f6fb0'),
('B','Baptist','Baptiste','#d2691e'),('F','Evangelical and free churches','Évangélique et Églises libres','#2e8b57'),('T','Pentecostal and charismatic','Pentecôtiste et charismatique','#c2185b'),
('A','Seventh-day Adventist','Adventiste du septième jour','#5d7a1f'),('N','New Apostolic','Néo-apostolique','#6b5b95'),('I','Independent or not yet identified','Indépendante ou non encore identifiée','#455a64')]
used={c['g'] for c in C};FAM=[f for f in FAM if f[0] in used]
FE={f[0]:f[1] for f in FAM};FF={f[0]:f[2] for f in FAM}
TRAD={'C':'Catholic','O':'Orthodox'}
SRC={'rcc':'Council of Christian Churches in Luxembourg, member list','own':'the church body’s own website','rel':'religion.lu directory of religious communities (Religioscope)','sit':'sitraka.lu list of verified church services','web':'public business directory (editus.lu)','wd':'Wikidata, church buildings in Luxembourg'}
SRCF={'rcc':'Conseil d’Églises chrétiennes au Luxembourg, liste des membres','own':'site internet de l’Église','rel':'répertoire religion.lu des communautés religieuses (Religioscope)','sit':'liste sitraka.lu des cultes vérifiés','web':'annuaire public (editus.lu)','wd':'Wikidata, édifices religieux du Luxembourg'}
ORDER=['rcc','own','rel','sit','web','wd']
# Catholic parish (33 parishes since 2018, Archdiocese map)
PAR=[(shape(f['geometry']).buffer(0),f['properties']['name'].strip(),f['properties'].get('description','').strip()) for f in json.load(open('/tmp/lx/raw/paren.json'))['features']]
def parish(la,lo):
    p=Point(lo,la);best=min(PAR,key=lambda x:x[0].distance(p));return best[1],best[2]
LANG=[(r'portugu|igreja|batista|lusófon|brasil','Portuguese'),(r'deutsch|gemeinde|fräikierch|evangelische','German'),(r'italian|chiesa','Italian'),(r'roman(ian)?\b|român','Romanian'),(r'russian','Russian'),(r'serbian','Serbian'),(r'greek','Greek'),(r'coptic','Arabic'),(r'danish','Danish'),(r'english|anglican|international|hillsong|all nations|oasis|lighthouse|mountain of fire|community church','English')]
CO=[];GEN=re.compile(r'^(church|église|eglise|kierch|kirche)$',re.I)
def tidy(n):
    n=re.sub(r'^église ','Église ',n);return n
for k,c in enumerate(sorted(C,key=lambda c:(c['n'].lower(),c['u']))):
    n=tidy(c['n']);nm=next(a for a in A if a['id']==c['u'])
    if GEN.match(n) or n=='Church': n=f"Church ({nm['name']})"
    d=[s for s in ORDER if s in c['src']]
    lt=list(c.get('lt') or [])
    for p,l in LANG:
        if re.search(p,n,re.I) and l not in lt: lt.append(l)
    net=c.get('net','');netf=net
    if c['g']=='C':
        pn,pd=parish(c['la'],c['lo']);net=f'Archdiocese of Luxembourg, parish {pn} ({pd})';netf=f'Archidiocèse de Luxembourg, paroisse {pn} ({pd})'
    dn=' · '.join(SRC[s] for s in d);dnf=' · '.join(SRCF[s] for s in d)
    a=c.get('addr','') if c['p'] in('address','street') else ''
    w=c.get('w') or ''
    if w and not w.startswith('http'): w='https://'+w
    lb='Service languages from the church’s list entry, plus any language the name shows' if c.get('lt') else 'Inferred from the church’s name'
    ti='d' if d else 's'
    CO.append(dict(id='L%03d'%(k+1),n=n,g=c['g'],fm=FE[c['g']],ff=FF[c['g']],fn=FF[c['g']],dn=dn,dnf=dnf,dnn=dnf,net=net,netf=netf,netn=netf,a=a,z=c.get('pc','') if a else '',b=nm['can'],cm=nm['com'],nt=nm['name'],ni=c['u'],
        la=round(c['la'],6),lo=round(c['lo'],6),p='address' if c['p'] in('address','street') else c['p'] if c['p'] in ('building','area') else 'area',w=w,t=TRAD.get(c['g'],'Protestant and other'),tb='directory' if d else 'name',ti=ti,ev='',lt=sorted(lt),
        lb=lb,ch=0,osm=c.get('osm',''),bld=''))
print(len(CO),collections.Counter(c['ti'] for c in CO),collections.Counter(c['g'] for c in CO),collections.Counter(c['p'] for c in CO))
routes=json.load(open('/tmp/lx/osm_routes.json'));AB=AREA.buffer(0.01)
lines=[]
for kinds,col,lab,mk in ((('train',),'#3d3d3d','Train lines (CFL)','RAIL'),(('tram',),'#0a7d3c','Tram line (Luxtram)','TRAM')):
    segs=set()
    for r in routes:
        if r['route'] in kinds:
            for s in r['segs']:
                if len(s)>1 and AB.intersects(LineString(s)): segs.add(json.dumps(s))
    lines.append({'n':lab,'c':col,'m':mk,'g':[json.loads(s) for s in segs]})
print([(l['n'],len(l['g'])) for l in lines])
st=[];seen=set()
for s in json.load(open('/tmp/lx/osm_stations.json')):
    la,lo,nm,kind,stn=s[0],s[1],s[2],s[3],s[4]
    if not nm or not AREA.buffer(0.002).contains(Point(lo,la)): continue
    typ='Tram' if kind=='tram_stop' else 'Train'
    if (nm,typ) in seen: continue
    seen.add((nm,typ));st.append([round(la,5),round(lo,5),nm,typ,0 if typ=='Tram' else 1])
print('stations',len(st),collections.Counter(x[3] for x in st))
D=dict(nta={'type':'FeatureCollection','features':NT},boro=BO,fam=[[f[0],f[1],f[3]] for f in FAM],famfr=[[f[0],f[2],f[3]] for f in FAM],famnl=[[f[0],f[2],f[3]] for f in FAM],cong=CO,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=NR,k=K,sens=sens,drop=drop,minr=MINR))
import os;os.makedirs('/tmp/lx/out',exist_ok=True)
json.dump(D,open('/tmp/lx/out/D.json','w'),ensure_ascii=False,separators=(',',':'))
print('D',os.path.getsize('/tmp/lx/out/D.json')//1024,'KB')
for f in sorted([f for f in NT if 'gr' in f['properties']],key=lambda f:f['properties']['gr'][0])[:15]:
    p=f['properties'];print(p['gr'],p['n'],p['b'],p['m']['pop'][0],p['m']['sa'][0],p['m']['ppc'][0],p['m']['chg'][0],p['cc'])
tp=sum(a['pop'] for a in A);print('pop',tp,'churches/10k',round(1e4*len(CO)/tp,2))
