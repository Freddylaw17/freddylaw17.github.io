import json,re,collections,numpy as np
from shapely import wkt
from shapely.geometry import mapping,Point,LineString
from shapely.ops import unary_union
from scipy.stats import spearmanr
A=json.load(open('/tmp/bx/areas.json'));AC=json.load(open('/tmp/bx/access.json'));C=json.load(open('/tmp/bx/churches0.json'))
CM=json.load(open('/tmp/bx/communes.json'))
for a in A:
    a['g']=wkt.loads(a['geom']);a['b']=CM[a['c']]['en'];a['need']=a['nowork'];a['name']=a['fr'] if a['fr']==a['nl'] else a['fr']+' / '+a['nl']
# stadsdeel Westpoort is mostly port; keep as group
feats=A
def pct(vals):
    v=np.array(vals,float);o=v.argsort();r=np.empty(len(v));r[o]=np.arange(len(v))
    for x in set(v.tolist()):
        m=v==x;r[m]=r[m].mean()
    return 100*r/(len(v)-1)
R=[a for a in A if a['pop']>=2000]
chmax=max(a['chg'] for a in R if a['chg'] is not None)
def need(a):
    if a['need'] is not None: return a['need']
    # district without published figure: city-part average weighted
    Q=[x for x in A if x['b']==a['b'] and x['need'] is not None];return sum(x['need']*x['pop'] for x in Q)/sum(x['pop'] for x in Q)
for a in A:
    a['nf']='' if a['need'] is not None else 'c'
    if any(x['b']==a['b'] and x['need'] is not None for x in A): a['needv']=need(a)
    else: a['needv']=None;a['nf']=''
def parts(walk):
    ppc=[AC[walk][a['id']]['ppc'] if AC[walk][a['id']]['ppc'] is not None else 1e9 for a in R]
    P1=pct([a['needv'] for a in R]);P2=pct(ppc);P3=pct([a['chg'] if a['chg'] is not None else 0 for a in R])
    return np.vstack([P1,P2,P3]).T
Pm=parts('1200');score=Pm.mean(1)
def ranks(s): o=(-s).argsort(kind='stable');r=np.empty(len(s),int);r[o]=np.arange(1,len(s)+1);return r
rk=ranks(score);n=len(R);NR=n;K=round(0.15*n);top5=n/5
rng=np.random.default_rng(20261223);Wt=rng.dirichlet([1,1,1],1000)
RR=np.array([ranks(Pm@w) for w in Wt]);lo=np.percentile(RR,5,axis=0).round().astype(int);hi=np.percentile(RR,95,axis=0).round().astype(int);robust=(RR<=top5).mean(0)>=0.95
def cmp(s2): r2=ranks(s2);return [round(float(spearmanr(score,s2)[0]),3),int(len(set(np.where(rk<=K)[0])&set(np.where(r2<=K)[0])))]
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1))}
drop={'Without need':cmp(Pm[:,[1,2]].mean(1)),'Without residents per church':cmp(Pm[:,[0,2]].mean(1)),'Without growth':cmp(Pm[:,[0,1]].mean(1))}
GR={a['id']:i for i,a in enumerate(R)};print('ranked',n,'K',K,'robust',robust.sum(),sens,drop)
# churches -> units
from shapely.strtree import STRtree
G=[a['g'] for a in A];TR=STRtree(G)
def unit(la,lo):
    p=Point(lo,la);c=TR.query(p,predicate='within')
    if len(c): return A[c[0]]['id']
    return A[int(TR.nearest(p))]['id']
pts=collections.Counter()
for c in C: c['u']=unit(c['la'],c['lo']);pts[c['u']]+=1
def r2(x,d=2): return None if x is None else round(float(x),d)
NT=[]
for a in A:
    i=a['id'];ac=AC['1200'][i]
    ok=a['pop']>=100
    m={'pop':[int(round(a['pop'])),None,1],'chg':[r2(a['chg']) if ok else None,None,1],'u15':[r2(a['u15']) if ok else None,None,1],'o65':[r2(a['o65']) if ok else None,None,1],
       'etr':[r2(a['abroad']) if ok else None,None,1],'sa':[r2(a['needv'],1) if ok else None,None,1],'pov':[r2(a['noneu']) if ok else None,None,1],
       'arr':[r2(a['arr']) if ok else None,None,1],'ch':[r2(1e4*pts[i]/a['pop']) if ok else None,None,1],
       'ppc':[r2(ac['ppc'],0),None,1],'beyond':[r2(ac['beyond'],1),None,1],'gap':[None,None,1]}
    p=dict(id=i,n=a['name'],nf=a['fr'],nn=a['nl'],b=a['b'],bf=CM[a['c']]['fr'],bn=CM[a['c']]['nl'],r='Brussels',cm=a['b'],cy='BE',res=a['pop']>=100,m=m,cc='')
    if i in GR:
        j=GR[i];m['gap'][0]=r2(score[j],1);p['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in Pm[j]]];p['cc']='l' if robust[j] else ''
    NT.append({'type':'Feature','properties':p,'geometry':json.loads(json.dumps(mapping(a['g'].simplify(0.00008,preserve_topology=True))))})
def rnd(o):
    if isinstance(o,float): return round(o,5)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    return o
for f in NT: f['geometry']=rnd(f['geometry'])
BO=[]
for k,v in sorted(CM.items(),key=lambda kv:kv[1]['en']):
    g=wkt.loads(v['geom']).simplify(0.0002,preserve_topology=True);c=g.representative_point()
    BO.append({'type':'Feature','properties':{'n':v['en'],'nf':v['fr'],'nn':v['nl'],'c':[round(c.y,4),round(c.x,4)]},'geometry':rnd(json.loads(json.dumps(mapping(g))))})
AREA=unary_union(G)
FAM=[('C','Catholic','Catholique','Katholiek','#b23a3a'),('K','Old Catholic','Vieille-catholique','Oudkatholiek','#c46a6a'),('O','Orthodox and Eastern','Orthodoxe et orientale','Orthodox en oosters','#8a6d1f'),
('E','Anglican','Anglicane','Anglicaans','#7d3c98'),('U','United Protestant and Reformed (EPUB and others)','Protestante unie et réformée (EPUB et autres)','Verenigd protestants en gereformeerd (VPKB en andere)','#0f7c86'),
('R','Reformed (other)','Réformée (autres)','Gereformeerd (overig)','#1f5f8b'),('L','Lutheran','Luthérienne','Luthers','#2f6fb0'),('W','Methodist','Méthodiste','Methodistisch','#a05a2c'),
('B','Baptist','Baptiste','Baptistisch','#d2691e'),('F','Evangelical and free churches','Évangélique et Églises libres','Evangelisch en vrij','#2e8b57'),('T','Pentecostal, charismatic and revival','Pentecôtiste, charismatique et Réveil','Pinkster, charismatisch en opwekking','#c2185b'),
('S','Salvation Army','Armée du Salut','Leger des Heils','#e0a020'),('A','Seventh-day Adventist','Adventiste du septième jour','Zevendedagsadventisten','#5d7a1f'),('I','Independent or not yet identified','Indépendante ou non encore identifiée','Onafhankelijk of nog niet vastgesteld','#455a64')]
used={c['g'] for c in C};FAM=[f for f in FAM if f[0] in used]
FE={f[0]:f[1] for f in FAM};FF={f[0]:f[2] for f in FAM};FN={f[0]:f[3] for f in FAM}
TRAD={'C':'Catholic','K':'Catholic','O':'Orthodox'}
SRC={'cacpe':'Register of Protestant and Evangelical places of worship (CACPE)','catho':'Catholic Church in Brussels, map of churches (Archdiocese of Mechelen-Brussels)'}
SRCF={'cacpe':'Répertoire des lieux de culte protestants et évangéliques (CACPE)','catho':'Église catholique à Bruxelles, carte des églises (archidiocèse de Malines-Bruxelles)'}
SRCN={'cacpe':'Register van protestantse en evangelische gebedshuizen (ACPEC/CACPE)','catho':'Katholieke Kerk in Brussel, kaart van de kerken (aartsbisdom Mechelen-Brussel)'}
ORDER=['cacpe','catho']
LANG=[(r'chin|chinois','Chinese'),(r'portugu|brasil|brésil|lusófon','Portuguese'),(r'hispan|españ|espagnol|iglesia|misión','Spanish'),(r'deutsch|allemand','German'),(r'roumain|român|romania','Romanian'),(r'polsk|polon','Polish'),(r'ital|chiesa|chiese','Italian'),(r'arab','Arabic'),(r'armén|armeens|armen','Armenian'),(r'russ|русск','Russian'),(r'korea|coréen','Korean'),(r'english|international|anglican|pro-cathedral','English'),(r'svensk|swedish','Swedish'),(r'dansk|danish','Danish'),(r'magyar','Hungarian'),(r'syriaque|syriac','Syriac'),(r'grec|greek','Greek'),(r'bulgar|ochridski','Bulgarian'),(r'serb|sava','Serbian')]
NETFN={"":("",""),"Apostolic Church (Belgium)":("Église apostolique belge","Apostolische Kerk (België)"),"Archdiocese of Mechelen-Brussels":("Archidiocèse de Malines-Bruxelles","Aartsbisdom Mechelen-Brussel"),"Assemblies of God (French-speaking Belgium)":("Assemblées de Dieu francophones de Belgique","Assemblies of God (Franstalig België)"),"Assemblées Protestantes Évangéliques de Belgique (Brethren)":("Assemblées protestantes évangéliques de Belgique (Frères)","Assemblées Protestantes Évangéliques de Belgique (Broeders)"),"Association of Protestant Evangelical Churches of Belgium (AEPEB)":("Association des Églises protestantes évangéliques de Belgique (AEPEB)","Vereniging van Evangelische Kerken van België (AEPEB)"),"Chiese Cristiane Italiane nel Nord Europa (Italian Pentecostal)":("Chiese Cristiane Italiane nel Nord Europa (pentecôtiste italienne)","Chiese Cristiane Italiane nel Nord Europa (Italiaans pinkster)"),"Church of England, Diocese in Europe":("Église d’Angleterre, diocèse en Europe","Church of England, bisdom in Europa"),"Church of God (Cleveland) in Belgium":("Église de Dieu en Belgique (Cleveland)","Kerk van God in België (Cleveland)"),"Churches affiliated with the United Protestant Church (EPUB)":("Églises affiliées à l’EPUB","Kerken aangesloten bij de VPKB"),"Churches in administrative agreement with the United Protestant Church (EPUB)":("Églises en entente administrative avec l’EPUB","Kerken met een administratieve overeenkomst met de VPKB"),"Concertation des Églises Indépendantes (CEI)":("Concertation des Églises indépendantes (CEI)","Concertation des Églises Indépendantes (CEI, onafhankelijke kerken)"),"Ecclesia (network of African-led churches)":("Ecclesia (réseau d’Églises africaines)","Ecclesia (netwerk van Afrikaanse kerken)"),"Evangelical Association of Baptist Churches of Belgium (AEEBB)":("Association évangélique d’Églises baptistes de Belgique (AEEBB)","Evangelische Associatie van Baptistenkerken in België (AEEBB)"),"Federal Synod of Protestant and Evangelical Churches (direct membership)":("Synode fédéral des Églises protestantes et évangéliques (membre direct)","Federale Synode van protestantse en evangelische kerken (rechtstreeks lid)"),"Fraternité des Églises du Réveil en Belgique (Revival churches)":("Fraternité des Églises du Réveil en Belgique","Fraternité des Églises du Réveil en Belgique (opwekkingskerken)"),"Free Methodist Church":("Église méthodiste libre","Vrije Methodistenkerk"),"Gereformeerd Overleg Vlaanderen (Reformed)":("Gereformeerd Overleg Vlaanderen (réformé)","Gereformeerd Overleg Vlaanderen"),"Liberal Protestant Church":("Église protestante libérale","Liberale Protestantse Kerk"),"Lutheran":("Luthérienne","Luthers"),"Lutheran churches":("Églises luthériennes","Lutherse kerken"),"Overleg van Autonome Evangelische Gemeenten (OAEG)":("Overleg van Autonome Evangelische Gemeenten (OAEG)","Overleg van Autonome Evangelische Gemeenten (OAEG)"),"Redeemed Christian Church of God":("Redeemed Christian Church of God","Redeemed Christian Church of God"),"Réseau Antioche (Antioch Network)":("Réseau Antioche","Réseau Antioche (Antiochië-netwerk)"),"Salvation Army":("Armée du Salut","Leger des Heils"),"Seventh-day Adventist Church (Belgium-Luxembourg Federation)":("Église adventiste du septième jour (Fédération Belgique-Luxembourg)","Kerk van de Zevendedagsadventisten (Federatie België-Luxemburg)"),"Union of Baptists in Belgium":("Union des baptistes en Belgique","Unie van Baptisten in België"),"United Protestant Church of Belgium (EPUB)":("Église protestante unie de Belgique (EPUB)","Verenigde Protestantse Kerk in België (VPKB)"),"Verbond van Vlaamse Pinkstergemeenten (Flemish Pentecostal churches)":("Verbond van Vlaamse Pinkstergemeenten (pentecôtistes flamands)","Verbond van Vlaamse Pinkstergemeenten"),"Vianova network":("Réseau Vianova","Vianova-netwerk"),"Vrije Evangelische Gemeenten (Free Evangelical Churches)":("Vrije Evangelische Gemeenten (Églises évangéliques libres)","Vrije Evangelische Gemeenten")}
CO=[];GEN=re.compile(r'^(church|kerk|église|eglise|chapelle|kapel)$',re.I)
for k,c in enumerate(sorted(C,key=lambda c:(c['n'].lower(),c['u']))):
    n=c['n'];nm=next(a for a in A if a['id']==c['u'])
    if GEN.match(n): n=f"{n} ({nm['fr']})"
    d=[s for s in ORDER if s in c['src']]
    lt=list(c.get('lt') or [])
    for p,l in LANG:
        if re.search(p,c['n'],re.I) and l not in lt: lt.append(l)
    net=c.get('net','')
    dn=' · '.join(SRC[s] for s in d);dnf=' · '.join(SRCF[s] for s in d);dnn=' · '.join(SRCN[s] for s in d)
    a=c.get('addr','') if c['p'] in('address','building') else ''
    w=c.get('w') or ''
    if w and not w.startswith('http'): w='https://'+w
    lb='Service languages listed in the CACPE register, plus any language the name shows' if c.get('lt') else 'Inferred from the church’s name'
    CO.append(dict(id='B%03d'%(k+1),n=n,g=c['g'],fm=FE[c['g']],ff=FF[c['g']],fn=FN[c['g']],dn=dn,dnf=dnf,dnn=dnn,net=net,netf=NETFN[net][0],netn=NETFN[net][1],a=a,z='',b=nm['b'],cm=nm['b'],nt=nm['name'],ni=c['u'],
        la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=w,t=TRAD.get(c['g'],'Protestant and other'),tb='directory' if d else 'name',ti='d' if d else 's',ev='',lt=sorted(lt),
        lb=lb,ch=0,osm=c.get('osm',''),bld=''))
print(len(CO),collections.Counter(c['ti'] for c in CO),collections.Counter(c['g'] for c in CO))
# layers
routes=json.load(open('/tmp/bx/osm_routes.json'));AB=AREA.buffer(0.01)
lines=[]
for kinds,col,lab,mk in ((('train',),'#3d3d3d','Train lines (SNCB/NMBS)','RAIL'),(('subway',),'#1f5fbf','Metro lines (STIB/MIVB)','METRO'),(('tram',),'#0a7d3c','Tram lines (STIB/MIVB)','TRAM')):
    segs=set()
    for r in routes:
        if r['route'] in kinds:
            for s in r['segs']:
                if len(s)>1 and AB.intersects(LineString(s)): segs.add(json.dumps(s))
    lines.append({'n':lab,'c':col,'m':mk,'g':[json.loads(s) for s in segs]})
print([(l['n'],len(l['g'])) for l in lines])
st=[];seen=set()
for s in json.load(open('/tmp/bx/osm_stations.json')):
    la,lo,nm,kind,stn=s[0],s[1],s[2],s[3],s[4]
    if not nm or not AREA.buffer(0.004).contains(Point(lo,la)): continue
    typ='Tram' if kind=='tram_stop' else ('Metro' if stn in('subway','light_rail') else 'Train')
    key=(nm,typ)
    if key in seen: continue
    seen.add(key);st.append([round(la,5),round(lo,5),nm,typ,0 if typ=='Tram' else 1])
print('stations',len(st),collections.Counter(x[3] for x in st))
D=dict(nta={'type':'FeatureCollection','features':NT},boro=BO,fam=[[f[0],f[1],f[4]] for f in FAM],famfr=[[f[0],f[2],f[4]] for f in FAM],famnl=[[f[0],f[3],f[4]] for f in FAM],cong=CO,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=NR,k=K,sens=sens,drop=drop))
json.dump(D,open('/tmp/bx/out/D.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print('D',os.path.getsize('/tmp/bx/out/D.json')//1024,'KB')
for f in sorted([f for f in NT if 'gr' in f['properties']],key=lambda f:f['properties']['gr'][0])[:15]:
    p=f['properties'];print(p['gr'],p['n'],p['b'],p['m']['pop'][0],p['m']['sa'][0],p['m']['ppc'][0],p['m']['chg'][0],p['cc'])
tp=sum(a['pop'] for a in A);print('pop',tp,'churches/10k',round(1e4*len(CO)/tp,2))
