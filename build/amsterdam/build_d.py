import json,re,collections,numpy as np
from shapely import wkt
from shapely.geometry import mapping,Point,LineString
from shapely.ops import unary_union
from scipy.stats import spearmanr
A=json.load(open('/tmp/ams/areas.json'));AC=json.load(open('/tmp/ams/access.json'));C=json.load(open('/tmp/ams/churches0.json'))
SD={'A':'Centrum','B':'Westpoort','E':'West','F':'Nieuw-West','K':'Zuid','M':'Oost','N':'Noord','S':'Weesp','T':'Zuidoost'}
for a in A:
    a['g']=wkt.loads(a['geom']);a['b']=SD[a['id'][6]]
    if a['chg'] is None and a['g24']>=500 and a['g19']<200: a['chg_new']=True
# stadsdeel Westpoort is mostly port; keep as group
feats=A
def pct(vals):
    v=np.array(vals,float);o=v.argsort();r=np.empty(len(v));r[o]=np.arange(len(v))
    for x in set(v.tolist()):
        m=v==x;r[m]=r[m].mean()
    return 100*r/(len(v)-1)
R=[a for a in A if a['pop']>=1000]
chmax=max(a['chg'] for a in R if a['chg'] is not None)
def need(a):
    if a['need'] is not None: return a['need']
    # district without published figure: city-part average weighted
    Q=[x for x in A if x['b']==a['b'] and x['need'] is not None];return sum(x['need']*x['pop'] for x in Q)/sum(x['pop'] for x in Q)
for a in A:
    a['nf']='' if a['need'] is not None else 'c'
    if any(x['b']==a['b'] and x['need'] is not None for x in A): a['needv']=need(a)
    else: a['needv']=11.5;a['nf']='g'
def parts(walk):
    ppc=[AC[walk][a['id']]['ppc'] if AC[walk][a['id']]['ppc'] is not None else 1e9 for a in R]
    P1=pct([a['needv'] for a in R]);P2=pct(ppc);P3=pct([a['chg'] if a['chg'] is not None else (chmax if a.get('chg_new') else 0) for a in R])
    return np.vstack([P1,P2,P3]).T
Pm=parts('1200');score=Pm.mean(1)
def ranks(s): o=(-s).argsort(kind='stable');r=np.empty(len(s),int);r[o]=np.arange(1,len(s)+1);return r
rk=ranks(score);n=len(R);NRANK=n;K=round(0.15*n);top5=n/5
rng=np.random.default_rng(20261222);Wt=rng.dirichlet([1,1,1],1000)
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
    m={'pop':[int(a['pop']),None,1],'chg':[r2(a['chg']),None,1]+(['n'] if a.get('chg_new') else []),'u15':[r2(a['u15']),None,1],'o65':[r2(a['o65']),None,1],
       'etr':[r2(a['abroad']),None,1],'sa':[r2(a['needv'],1),None,1]+([a['nf']] if a['nf'] and a['needv'] is not None else []),'pov':[r2(a['soc'],0) if a['pop']>=100 else None,None,1],
       'med':[int(round(a['inc']*1000)) if a['inc'] else None,None,1],'ch':[r2(1e4*pts[i]/a['pop']) if a['pop']>=100 else None,None,1],
       'ppc':[r2(ac['ppc'],0),None,1],'beyond':[r2(ac['beyond'],1),None,1],'gap':[None,None,1]}
    p=dict(id=i,n=a['name'],b=a['b'],r='Amsterdam',cm='Amsterdam' if a['b']!='Weesp' else 'Weesp',cy='NL',res=a['pop']>=100,m=m,cc='')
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
for b in SD.values():
    g=unary_union([a['g'] for a in A if a['b']==b]).buffer(0.0002).buffer(-0.0002).simplify(0.0002,preserve_topology=True);c=g.representative_point()
    BO.append({'type':'Feature','properties':{'n':b,'c':[round(c.y,4),round(c.x,4)]},'geometry':rnd(json.loads(json.dumps(mapping(g))))})
AREA=unary_union(G)
FAM=[('C','Catholic','Rooms-katholiek','#b23a3a'),('K','Old Catholic','Oud-katholiek','#c46a6a'),('O','Orthodox and Eastern','Orthodox en oosters','#8a6d1f'),
('P','Protestant Church in the Netherlands and united Protestant','Protestantse Kerk in Nederland en verwant','#0f7c86'),('R','Reformed (CGK, NGK, Gereformeerde Gemeenten)','Gereformeerd (CGK, NGK, Gereformeerde Gemeenten)','#1f5f8b'),
('L','Lutheran','Luthers','#2f6fb0'),('E','Anglican','Anglicaans','#7d3c98'),('M','Mennonite','Doopsgezind','#8d6e63'),('V','Moravian','Evangelische Broedergemeente','#6d8a3a'),('W','Methodist','Methodistisch','#a05a2c'),
('B','Baptist','Baptistisch','#d2691e'),('F','Evangelical and free churches','Evangelisch en vrij','#2e8b57'),('T','Pentecostal and charismatic','Pinkster en charismatisch','#c2185b'),
('S','Salvation Army','Leger des Heils','#e0a020'),('A','Adventist','Adventistisch','#5d7a1f'),('I','Independent or not yet identified','Onafhankelijk of nog niet vastgesteld','#455a64')]
used={c['g'] for c in C};FAM=[f for f in FAM if f[0] in used]
FE={f[0]:f[1] for f in FAM};FF={f[0]:f[2] for f in FAM}
TRAD={'C':'Catholic','K':'Catholic','O':'Orthodox'}
SRC={'pka':'Protestant Church Amsterdam, list of church places','rvk':'Council of Churches Amsterdam, member churches','abc':'Union of Baptist and CAMA churches (Unie-ABC), member list','skin':'SKIN (migrant churches), list of member churches','kt':'kerktijden.nl church directory','wiki':'Dutch Wikipedia, list of churches in Amsterdam'}
SRCN={'pka':'Protestantse Kerk Amsterdam, overzicht kerkplekken','rvk':'Raad van Kerken Amsterdam, aangesloten kerken','abc':'Unie van Baptisten- en CAMA-gemeenten (Unie-ABC), ledenlijst','skin':'SKIN (migrantenkerken), lijst deelnemende kerken','kt':'kerktijden.nl, kerkenoverzicht','wiki':'Nederlandstalige Wikipedia, lijst van kerken in Amsterdam'}
ORDER=['pka','rvk','abc','skin','kt','wiki']
LANG=[(r'chinese|cama|yan chuen','Chinese'),(r'brazil|braziliaanse|assembleia|fatima|f[aá]tima','Portuguese'),(r'ven y ve|ministerio|encuentro','Spanish'),(r'deutsche','German'),(r'waals|walloon','French'),(r'kachin','Kachin'),(r'gunung batu|gereja|perki','Indonesian'),(r'syriac|syrisch','Syriac'),(r'armen','Armenian'),(r'russian|nikolaas van myra','Russian'),(r'english|christ church|engelse kerk|begijnhof','English')]
CO=[];GEN=re.compile(r'^(church|kerk|protestant church|catholic church)$',re.I)
for k,c in enumerate(sorted(C,key=lambda c:(c['n'].lower(),c['u']))):
    n=c['n'];nm=next(a for a in A if a['id']==c['u'])
    if GEN.match(n): n=f"{n} ({nm['name']})"
    d=[s for s in ORDER if s in c['src']]
    lt=sorted({l for p,l in LANG if re.search(p,c['n']+' '+c.get('bld',''),re.I)})
    a=c.get('addr','') if c['p']=='address' else ''
    CO.append(dict(id='A%03d'%(k+1),n=n,g=c['g'],fm=FE[c['g']],ff=FF[c['g']],dn=' · '.join(SRC[s] for s in d),dnf=' · '.join(SRCN[s] for s in d),a=a,z='',b=nm['b'],cm=nm['b'],nt=nm['name'],ni=c['u'],
        la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=(c['w'] if not c['w'] or c['w'].startswith('http') else 'https://'+c['w']),t=TRAD.get(c['g'],'Protestant and other'),tb='directory' if d else 'name',ti='d' if d else 's',ev='',lt=lt,
        lb='Inferred from the church’s name',ch=0,osm=c.get('osm',''),bld=c.get('bld','')))
print(len(CO),collections.Counter(c['ti'] for c in CO),collections.Counter(c['g'] for c in CO))
# layers
routes=json.load(open('/tmp/ams/osm_routes.json'));AB=AREA.buffer(0.01)
lines=[]
for kinds,col,lab,mk in ((('train',),'#3d3d3d','Train lines (NS)','RAIL'),(('subway',),'#1f5fbf','Metro lines (GVB)','METRO'),(('tram',),'#0a7d3c','Tram lines (GVB)','TRAM')):
    segs=set()
    for r in routes:
        if r['route'] in kinds:
            for s in r['segs']:
                if len(s)>1 and AB.intersects(LineString(s)): segs.add(json.dumps(s))
    lines.append({'n':lab,'c':col,'m':mk,'g':[json.loads(s) for s in segs]})
print([(l['n'],len(l['g'])) for l in lines])
st=[];seen=set()
for s in json.load(open('/tmp/ams/osm_stations.json')):
    la,lo,nm,kind,stn=s[0],s[1],s[2],s[3],s[4]
    if not nm or not AREA.buffer(0.004).contains(Point(lo,la)): continue
    typ='Tram' if kind=='tram_stop' else ('Metro' if stn in('subway','light_rail') else 'Train')
    key=(nm,typ)
    if key in seen: continue
    seen.add(key);st.append([round(la,5),round(lo,5),nm,typ,0 if typ=='Tram' else 1])
print('stations',len(st),collections.Counter(x[3] for x in st))
D=dict(nta={'type':'FeatureCollection','features':NT},boro=BO,fam=[[f[0],f[1],f[3]] for f in FAM],famfr=[[f[0],f[2],f[3]] for f in FAM],cong=CO,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=NRANK,k=K,sens=sens,drop=drop))
json.dump(D,open('/tmp/ams/out/D.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print('D',os.path.getsize('/tmp/ams/out/D.json')//1024,'KB')
for f in sorted([f for f in NT if 'gr' in f['properties']],key=lambda f:f['properties']['gr'][0])[:15]:
    p=f['properties'];print(p['gr'],p['n'],p['b'],p['m']['pop'][0],p['m']['sa'][0],p['m']['ppc'][0],p['m']['chg'][0],p['cc'])
tp=sum(a['pop'] for a in A);print('pop',tp,'churches/10k',round(1e4*len(CO)/tp,2))
