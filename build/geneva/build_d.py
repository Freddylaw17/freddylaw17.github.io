# Assemble D.json for the Grand Genève map: units, groups, churches, layers, Gap Index
import json,pickle,re,collections,numpy as np
from shapely import wkt
from shapely.geometry import mapping,shape,Point
from shapely.ops import unary_union
G='/tmp/gva/'
U=pickle.load(open(G+'units.pkl','rb'));A={a['id']:a for a in json.load(open(G+'areas.json'))};AC=json.load(open(G+'access.json'))
C=pickle.load(open(G+'churches.pkl','rb'))
SECT={'PAQUIS NAVIGATION':'Pâquis-Navigation','DELICES GROTTES':'Délices-Grottes','SAINT-JEAN AIRE':'Saint-Jean-Aïre','SAINT-GERVAIS CHANTEPOULET':'Saint-Gervais-Chantepoulet','CITE-CENTRE':'Cité-Centre','EAUX-VIVES LAC':'Eaux-Vives-Lac','JONCTION':'Jonction','PLAINPALAIS':'Plainpalais','CHAMPEL':'Champel','CLUSE PHILOSOPHES':'Cluse-Philosophes','LA CLUSE PHILOSOPHES':'Cluse-Philosophes','BOUCHET MOILLEBEAU':'Bouchet-Moillebeau','SERVETTE PETIT-SACONNEX':'Servette-Petit-Saconnex','SECHERON-PREGNY':'Sécheron-Prégny','SECHERON PREGNY':'Sécheron-Prégny','ACACIAS':'Acacias','FLORISSANT MALAGNOU':'Florissant-Malagnou','EAUX-VIVES FRONTENEX':'Eaux-Vives-Frontenex','EAUX-VIVES CLOS':'Eaux-Vives-Clos','SAINT-JEAN':'Saint-Jean','GROTTES':'Grottes','CHAMPEL':'Champel','PETIT-SACONNEX':'Petit-Saconnex','PALAIS':'Palais','CLUSE':'Cluse','EAUX-VIVES':'Eaux-Vives','JONCTION PLAINPALAIS':'Jonction-Plainpalais','SECHERON PRIEURE':'Sécheron-Prieuré','ONU-RIGOT':'ONU-Rigot','GRAND-PRE VERMONT':'Grand-Pré-Vermont','BATIE ACACIAS':'Bâtie-Acacias','CHAMPEL ROSERAIE':'Champel-Roseraie','CHARMILLES CHATELAINE':'Charmilles-Châtelaine'}
EPCI={'240100750':'Pays de Gex','247400690':'Genevois (Saint-Julien)','200011773':'Annemasse Agglo','247400583':'Arve et Salève','247400724':'Pays Rochois','200000172':'Faucigny-Glières','200067551':'Thonon Agglomération','240100891':'Terre Valserhône'}
def grp(u,a):
    if u['kind']=='sector':return 'Ville de Genève','Canton de Genève'
    if u['country']=='CH': return ('Canton de Genève (other communes)' if a['area']=='Canton de Genève' else 'District de Nyon'),('Canton de Genève' if a['area']=='Canton de Genève' else 'Vaud')
    return EPCI[u['epci']],a['area']
feats=[];geoms=collections.defaultdict(list);NAME={}
for u in U:
    a=A[u['id']];g=wkt.loads(u['geom']) if isinstance(u['geom'],str) else u['geom']
    b,r=grp(u,a)
    n=SECT.get(a['name'].upper(),None) if u['kind']=='sector' else a['name']
    if n is None: n=a['name'].title(); print('sector name?',a['name'])
    NAME[u['id']]=(n,b,r,a['commune'])
    geoms[b].append(g)
    feats.append(dict(u=u,a=a,g=g,n=n,b=b,r=r))
# ---- need: fill missing with group pop-weighted mean, then within-country percentile among ranked
for f in feats:
    a=f['a'];f['need']=a['need'];f['nf']=''
grpneed=collections.defaultdict(lambda:[0,0])
for f in feats:
    if f['need'] is not None: q=grpneed[f['b']];q[0]+=f['need']*f['a']['pop'];q[1]+=f['a']['pop']
for f in feats:
    if f['need'] is None and grpneed[f['b']][1]: f['need']=grpneed[f['b']][0]/grpneed[f['b']][1];f['nf']='c'
def pct(vals):  # percentile rank 0-100, average ties
    v=np.array(vals,float);o=v.argsort();r=np.empty(len(v));r[o]=np.arange(len(v))
    for x in set(v.tolist()):
        m=v==x;r[m]=r[m].mean()
    return 100*r/(len(v)-1) if len(v)>1 else np.zeros(len(v))
R=[f for f in feats if f['a']['pop']>=1000]
print('ranked',len(R))
def parts(walk,need_on=True):
    ppc=[]
    for f in R:
        x=AC[walk][f['u']['id']];ppc.append(x['ppc'] if x['ppc'] is not None else 1e9)
    P2=pct(ppc);P3=pct([f['a']['chg'] if f['a']['chg'] is not None else 0 for f in R])
    P1=np.zeros(len(R))
    for c in ('CH','FR'):
        idx=[i for i,f in enumerate(R) if f['u']['country']==c]
        P1[idx]=pct([R[i]['need'] for i in idx])
    return np.vstack([P1,P2,P3]).T
Pm=parts('1200');score=Pm.mean(1)
def ranks(s): o=(-s).argsort(kind='stable');r=np.empty(len(s),int);r[o]=np.arange(1,len(s)+1);return r
rk=ranks(score);n=len(R);K=round(0.15*n);top5=n/5
rng=np.random.default_rng(20261222);W=rng.dirichlet([1,1,1],1000)
RR=np.array([ranks(Pm@w) for w in W])
lo=np.percentile(RR,5,axis=0).round().astype(int);hi=np.percentile(RR,95,axis=0).round().astype(int);robust=(RR<=top5).mean(0)>=0.95
from scipy.stats import spearmanr
def cmp(s2):
    r2=ranks(s2);return [round(float(spearmanr(score,s2)[0]),3),int(len(set(np.where(rk<=K)[0])&set(np.where(r2<=K)[0])))]
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1))}
drop={'Without need':cmp(Pm[:,[1,2]].mean(1)),'Without residents per church':cmp(Pm[:,[0,2]].mean(1)),'Without growth':cmp(Pm[:,[0,1]].mean(1))}
GR={f['u']['id']:(i) for i,f in enumerate(R)}
print('K',K,'robust',robust.sum(),sens,drop)
# ---- churches per unit
pts={u['id']:0 for u in U}
for c in C: pts[c['u']]=pts.get(c['u'],0)+1
def r2(x,d=2): return None if x is None else round(float(x),d)
NT=[]
for f in feats:
    u,a=f['u'],f['a'];i=u['id'];FL='v' if u['kind']=='sector' else f['nf'];ac=AC['1200'][i];ch=u['country']=='CH'
    m={'pop':[int(round(a['pop'])),None,1],'chg':[r2(a['chg']),None,1],'u15':[r2(a['u15']),None,1],'o65':[r2(a['o65']),None,1],
       'etr':[r2(a['frn']),None,1],'sa':[r2(f['need']) if ch else None,None,1]+([FL] if ch and FL else []),'pov':[r2(f['need']) if not ch else None,None,1]+([FL] if not ch and FL else []),
       'med':[a.get('inc') if not ch else None,None,1],'ch':[r2(1e4*pts[i]/a['pop']) if a['pop'] else None,None,1],
       'ppc':[r2(ac['ppc'],0),None,1],'beyond':[r2(ac['beyond'],1),None,1],'gap':[None,None,1]}
    p=dict(id=i,n=f['n'],b=f['b'],r=f['r'],cm=a['commune'],cy=u['country'],res=a['pop']>=100,m=m,cc='')
    if i in GR:
        j=GR[i];m['gap'][0]=r2(score[j],1);p['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in Pm[j]]];p['cc']='l' if robust[j] else ''
        if f['nf']=='c': m['gap'].append('c')
    g=f['g'].simplify(0.0002,preserve_topology=True)
    NT.append({'type':'Feature','properties':p,'geometry':json.loads(json.dumps(mapping(g)))})
def rnd(o):
    if isinstance(o,float): return round(o,5)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    return o
for f in NT: f['geometry']=rnd(f['geometry'])
BO=[]
for b,gs in geoms.items():
    g=unary_union(gs).buffer(0.0003).buffer(-0.0003).simplify(0.0004,preserve_topology=True);c=g.representative_point()
    BO.append({'type':'Feature','properties':{'n':b,'c':[round(c.y,4),round(c.x,4)]},'geometry':rnd(json.loads(json.dumps(mapping(g))))})
AREA=unary_union([f['g'] for f in feats])
# ---- families
FAM=[('C','Catholic','Catholique','#b23a3a'),('K','Christ-Catholic (Old Catholic)','Catholique-chrétienne','#c46a6a'),('O','Orthodox and Eastern','Orthodoxe et orientale','#8a6d1f'),('P','Reformed and United Protestant','Réformée et protestante unie','#0f7c86'),('E','Anglican and Episcopal','Anglicane et épiscopale','#7d3c98'),('L','Lutheran','Luthérienne','#2f6fb0'),('F','Evangelical and free churches','Évangélique et libre','#2e8b57'),('B','Baptist','Baptiste','#d2691e'),('T','Pentecostal and charismatic','Pentecôtiste et charismatique','#c2185b'),('S','Salvation Army','Armée du Salut','#e0a020'),('A','Adventist','Adventiste','#5d7a1f'),('M','Mennonite','Mennonite','#8d6e63'),('I','Independent and international','Indépendante et internationale','#455a64')]
used={c['g'] for c in C};FAM=[f for f in FAM if f[0] in used]
FE={f[0]:f[1] for f in FAM};FF={f[0]:f[2] for f in FAM}
TRAD={'C':'Catholic','K':'Catholic','O':'Orthodox'}
SRCF={'ecr':'Église catholique romaine à Genève, liste des paroisses','res':'Réseau évangélique suisse (RES), liste des églises','sirene':'Répertoire Sirene de l’INSEE (activité 94.91Z)','web':'site de l’église'}
SRC={'ecr':'Catholic Church in Geneva, parish list','res':'Swiss Evangelical Network (RES), church list','sirene':'INSEE Sirene register (activity 94.91Z)','web':'church website'}
GEN=re.compile(r"^(église|eglise|temple|chapelle|église catholique|église protestante|temple protestant|paroisse catholique|église réformée|église paroissiale)$",re.I)
CO=[]
for k,c in enumerate(sorted(C,key=lambda c:(c['n'],c['u']))):
    n=re.sub(r'\s*\(\)\s*$','',c['n']).strip();nm,b,r,cm=NAME[c['u']]
    if GEN.match(n): n=f'{n} ({cm})'
    d=[s for s in c['src'] if s!='osm']
    dn=' · '.join(SRC[s] for s in d);dnf=' · '.join(SRCF[s] for s in d)
    if c.get('parish'): dn+=(' · ' if dn else '')+c['parish'];dnf+=(' · ' if dnf else '')+c['parish']
    p={'building':'building','address':'address','street':'address','area':'area'}[c['p']]
    a=c.get('addr') or '' if p=='address' else ''
    CO.append(dict(id='G%03d'%(k+1),n=n,g=c['g'],fm=FE[c['g']],ff=FF[c['g']],dn=dn,dnf=dnf,a=a,z='',b=b,cm=cm,nt=nm,ni=c['u'],la=round(c['la'],6),lo=round(c['lo'],6),p=p,w=c.get('w') or '',
        t=TRAD.get(c['g'],'Protestant and other'),tb='directory' if d else 'name',ti='d' if d else 's',ev='',lt=c['lang'],lb='Named by the church, its directory or its website',ch=0,osm=c.get('osm','')))
print(collections.Counter(c['ti'] for c in CO),collections.Counter(c['p'] for c in CO))
# ---- layers
rail=json.load(open(G+'raw/rail.json'))
from shapely.geometry import LineString
AB=AREA.buffer(0.02)
lines=[]
for kind,col,lab in (('rail','#3d3d3d','Train lines (Léman Express, CFF/SBB, SNCF, NStCM)'),('tram','#0a7d3c','Tram lines (TPG)')):
    gs=[x[2] for x in rail if (x[0]==kind or (kind=='tram' and x[0]=='light_rail')) and AB.intersects(LineString(x[2]))]
    lines.append({'n':lab,'c':col,'m':kind.upper(),'g':[[[round(p[0],5),round(p[1],5)] for p in q] for q in gs]})
st=[];seen=set()
for s in json.load(open(G+'raw/stations.json')):
    if s[3] not in ('station','halt','tram_stop'): continue
    if not AREA.buffer(0.005).contains(Point(s[1],s[0])): continue
    key=(s[2],s[3]=='tram_stop')
    if key in seen: continue
    seen.add(key);st.append([round(s[0],5),round(s[1],5),s[2],'Train' if s[3]!='tram_stop' else 'Tram',1 if s[3]!='tram_stop' else 0])
print('stations',len(st),sum(x[4] for x in st))
D=dict(nta={'type':'FeatureCollection','features':NT},boro=BO,fam=[[f[0],f[1],f[3]] for f in FAM],famfr=[[f[0],f[2],f[3]] for f in FAM],cong=CO,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=len(R),k=K,sens=sens,drop=drop))
json.dump(D,open(G+'out/D.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print('D size',os.path.getsize(G+'out/D.json')//1024,'KB')
G20=sorted([f for f in NT if 'gr' in f['properties']],key=lambda f:f['properties']['gr'][0])[:20]
for f in G20: p=f['properties'];print(p['gr'],p['n'],p['b'],p['m']['pop'][0],p['m']['gap'][0],p['cc'])
