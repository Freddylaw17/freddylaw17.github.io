import json,re,collections,numpy as np
from shapely import wkt
from shapely.geometry import mapping,Point,LineString
from shapely.ops import unary_union
from scipy.stats import spearmanr
A=json.load(open('/tmp/ba/areas.json'));AC=json.load(open('/tmp/ba/access.json'));C=json.load(open('/tmp/ba/churches0.json'))
for a in A:
    a['g']=wkt.loads(a['geom'])
# stadsdeel Westpoort is mostly port; keep as group
feats=A
def pct(vals):
    v=np.array(vals,float);o=v.argsort();r=np.empty(len(v));r[o]=np.arange(len(v))
    for x in set(v.tolist()):
        m=v==x;r[m]=r[m].mean()
    return 100*r/(len(v)-1)
R=[a for a in A if a['pop']>=1000]
for a in A:
    a['nf']='';a['needv']=a['ipmh']
def parts(walk):
    ppc=[AC[walk][a['id']]['ppc'] if AC[walk][a['id']]['ppc'] is not None else 1e9 for a in R]
    P1=pct([a['needv'] for a in R]);P2=pct(ppc);P3=pct([a['chg'] for a in R])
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
for c in C:
    if c.get('la') is None: c['u']=None;continue
    c['u']=unit(c['la'],c['lo']);pts[c['u']]+=1
    if c['p']=='area':
        g=next(a['g'] for a in A if a['id']==c['u']).representative_point();c['la'],c['lo']=g.y,g.x
def r2(x,d=2): return None if x is None else round(float(x),d)
NT=[]
for a in A:
    i=a['id'];ac=AC['1200'][i]
    m={'pop':[int(a['pop']),None,1],'chg':[r2(a['chg'],1),None,1,'c'],'u15':[r2(a['u15']),None,1],'o65':[r2(a['o65']),None,1],
       'etr':[r2(a['o80'],1),None,1],'sa':[r2(a['needv'],1),None,1],'pov':[r2(a['conv'],1),None,1],
       'med':[None,None,1],'ch':[r2(1e4*pts[i]/a['pop']) if a['pop']>=100 else None,None,1],
       'ppc':[r2(ac['ppc'],0),None,1],'beyond':[r2(ac['beyond'],1),None,1],'gap':[None,None,1]}
    p=dict(id=i,n=a['name'],b=a['b'],r='Buenos Aires',cm=a['b'],cy='AR',res=a['pop']>=100,m=m,cc='')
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
for b in sorted({a['b'] for a in A},key=lambda b:min(x['dcode'] for x in A if x['b']==b)):
    g=unary_union([a['g'] for a in A if a['b']==b]).buffer(0.0002).buffer(-0.0002).simplify(0.0002,preserve_topology=True);c=g.representative_point()
    BO.append({'type':'Feature','properties':{'n':b,'c':[round(c.y,4),round(c.x,4)]},'geometry':rnd(json.loads(json.dumps(mapping(g))))})
AREA=unary_union(G)
import sys;sys.path.insert(0,'/tmp/ba/build');from classify import FAMS
FAM=FAMS
used={c['g'] for c in C};FAM=[f for f in FAM if f[0] in used]
FE={f[0]:f[1] for f in FAM};FF={f[0]:f[2] for f in FAM}
TRAD={'C':'Catholic','O':'Orthodox'}
SRC={'gc':'GCatholic.org church list','rc':'National Register of Worship (Catholic parishes)','osm':'OpenStreetMap','ov':'Overture Maps places'}
SRCN={'gc':'lista de iglesias de GCatholic.org','rc':'Registro Nacional de Cultos (parroquias católicas)','osm':'OpenStreetMap','ov':'lugares de Overture Maps'}
ORDER=['gc','rc','osm','ov']
LANG=[(r'chin[oa]\\b|chinese|華|台灣|taiwan','Chinese'),(r'corean[oa]|korean|한','Korean'),(r'ucrani|ukrain','Ukrainian'),(r'alem[aá]n|deutsch|german|evangelische|kirche','German'),(r'english|\\bchurch\\b|fellowship|\\bst [a-z]+ s\\b|saint |scots|holy trinity|anglican','English'),(r'\\brus[ao]\\b|russian','Russian'),(r'armeni','Armenian'),(r'griega|greek','Greek'),(r'sir[io]|siria|antioqu|maronit|melquit|libanes','Arabic'),(r'danesa|dinamarq|danish','Danish'),(r'sueca|swedish|nordica|noruega|norweg|finland','Nordic'),(r'portugu|brasil|brazil|universal|deus é amor|congregação','Portuguese (Brazilian)'),(r'boliv','Bolivian community'),(r'paragua','Paraguayan community'),(r'peru','Peruvian community'),(r'gitan|roman[ií]','Romani'),(r'japon|japan|日本','Japanese'),(r'rumana|romanian|român','Romanian'),(r'serbi','Serbian'),(r'copt','Coptic'),(r'polac|polish|polsk','Polish'),(r'ital','Italian'),(r'fran[cç]','French')]
CO=[];GEN=re.compile(r'^(iglesia|iglesia evangélica|iglesia evangelica|iglesia cristiana|iglesia cristiana evangélica|iglesia cristiana evangelica|iglesia evangélica pentecostal|iglesia evangelica pentecostal|iglesia universal|universal|iglesia adventista del séptimo día|iglesia adventista del septimo dia|iglesia del nazareno|iglesia de dios|templo evangélico|parroquia san josé|parroquia san cayetano|parroquia nuestra señora de luján|parroquia sagrado corazón de jesús|parroquia santa rita|parroquia cristo rey|catedral de la fe|iglesia bautista|asamblea de dios|iglesia asamblea de dios|rey de reyes|parroquia|capilla|iglesia católica|igreja|igreja evangelica|comunidade evangélica|comunidade cristã|centro evangélico|centro de ajuda|igreja universal do reino de deus|igreja maná|maná|assembleia de deus|igreja do nazareno|igreja adventista do sétimo dia|igreja adventista do setimo dia|exército de salvação|igreja presbiteriana|igreja pentecostal|igreja lusitana católica apostólica evangélica|igreja evangélica baptista|igreja de cristo|deus é amor|orthodox church|salvation army|igreja nossa senhora da conceição|igreja de nossa senhora da conceição|igreja são pedro|igreja de são pedro|igreja de santo antónio|igreja da misericórdia)$',re.I)
for k,c in enumerate(sorted(C,key=lambda c:(c['n'].lower(),c['u'] or ''))):
    n=c['n'];nm=next((a for a in A if a['id']==c['u']),{'name':'','b':''})
    if GEN.match(n): n=f"{n} ({nm['name']})"
    d=[s for s in ORDER if s in c['src']]
    lt=sorted({l for p,l in LANG if re.search(p,c['n']+' '+c.get('bld',''),re.I)})
    a=''
    CO.append(dict(id='L%03d'%(k+1),n=n,g=c['g'],fm=FE[c['g']],ff=FF[c['g']],dn=' · '.join(SRC[s] for s in d),dnf=' · '.join(SRCN[s] for s in d),a=a,z='',b=nm['b'],cm=nm['b'],nt=nm['name'],ni=c['u'],
        la=round(c['la'],6) if c['la'] is not None else None,lo=round(c['lo'],6) if c['lo'] is not None else None,p=c['p'],w=(c['w'] if not c['w'] or c['w'].startswith('http') else 'https://'+c['w']),t=TRAD.get(c['g'],'Protestant and other'),tb='directory' if ('gc' in d or 'rc' in d) else 'name',ti='d' if ('gc' in d or 'rc' in d) else 's',ev=c.get('gev',''),lt=lt,
        lb='Inferred from the church’s name',ch=0,osm=c.get('osm',''),bld=c.get('bld',''),fed=(c.get('par') or '')+((' · ' if c.get('par') else '')+c['dio'] if c.get('dio') else '')))
print(len(CO),collections.Counter(c['ti'] for c in CO),collections.Counter(c['g'] for c in CO))
# layers
routes=json.load(open('/tmp/ba/osm_routes.json'));AB=AREA.buffer(0.01)
lines=[]
for kinds,col,lab,mk in ((('train',),'#3d3d3d','Suburban train lines','RAIL'),(('subway',),'#1f5fbf','Subte (metro) lines','METRO'),(('light_rail','tram'),'#0a7d3c','Premetro and tram','TRAM')):
    segs=set()
    for r in routes:
        if r['route'] in kinds:
            if r['route']=='train' and re.search(r'Tren Patag|Larga distancia|Mar del Plata|Rosario|C[oó]rdoba|Tucum[aá]n|Bah[ií]a Blanca|Junín|Pehuajó|Bragado|Lincoln|Tren de las Sierras|Chivilcoy|Justo Daract|Mendoza|Tren de la Costa',(r.get('name') or '')+' '+(r.get('network') or '')) and 'Tren de la Costa' not in (r.get('name') or ''): continue
            for sg in r['segs']:
                if len(sg)>1 and AB.intersects(LineString(sg)): segs.add(json.dumps(sg))
    lines.append({'n':lab,'c':col,'m':mk,'g':[json.loads(x) for x in segs]})
print([(l['n'],len(l['g'])) for l in lines])
st=[];seen=set()
for s in json.load(open('/tmp/ba/osm_stations.json')):
    la,lo,nm,kind,stn=s[0],s[1],s[2],s[3],s[4]
    if not nm or not AREA.buffer(0.002).contains(Point(lo,la)): continue
    typ='Tram' if kind=='tram_stop' or stn=='light_rail' else ('Metro' if stn=='subway' else 'Train')
    key=(nm,typ)
    if key in seen: continue
    seen.add(key);st.append([round(la,5),round(lo,5),nm,typ,0 if typ=='Tram' else 1])
print('stations',len(st),collections.Counter(x[3] for x in st))
D=dict(nta={'type':'FeatureCollection','features':NT},boro=BO,fam=[[f[0],f[1],f[3]] for f in FAM],famfr=[[f[0],f[2],f[3]] for f in FAM],cong=CO,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=NRANK,k=K,sens=sens,drop=drop))
json.dump(D,open('/tmp/ba/out/D.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print('D',os.path.getsize('/tmp/ba/out/D.json')//1024,'KB')
for f in sorted([f for f in NT if 'gr' in f['properties']],key=lambda f:f['properties']['gr'][0])[:15]:
    p=f['properties'];print(p['gr'],p['n'],p['b'],p['m']['pop'][0],p['m']['sa'][0],p['m']['ppc'][0],p['m']['chg'][0],p['cc'])
tp=sum(a['pop'] for a in A);print('pop',tp,'churches/10k',round(1e4*len(CO)/tp,2))
print(collections.Counter(c['p'] for c in CO))
