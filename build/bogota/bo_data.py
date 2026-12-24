# Build D.json for the Bogotá map: cadastral sectors with measures + Gap Index, localidades, churches, transport layers.
import pickle,json,math,collections,numpy as np,re,sys,glob
sys.path.insert(0,'/tmp/bo/build')
from shapely.geometry import mapping,shape,Point
from shapely.ops import unary_union
from churches import FAM,norm,dist
W='/tmp/bo/work/';R='/tmp/bo/raw/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
C=pickle.load(open(W+'cong.pkl','rb')); ACC=pickle.load(open(W+'access.pkl','rb'))
LOCN={'ANTONIO NARIÑO':'Antonio Nariño','BARRIOS UNIDOS':'Barrios Unidos','BOSA':'Bosa','CANDELARIA':'La Candelaria','CHAPINERO':'Chapinero','CIUDAD BOLIVAR':'Ciudad Bolívar','ENGATIVA':'Engativá','FONTIBON':'Fontibón','KENNEDY':'Kennedy','LOS MARTIRES':'Los Mártires','PUENTE ARANDA':'Puente Aranda','RAFAEL URIBE URIBE':'Rafael Uribe Uribe','SAN CRISTOBAL':'San Cristóbal','SANTA FE':'Santa Fe','SUBA':'Suba','SUMAPAZ':'Sumapaz','TEUSAQUILLO':'Teusaquillo','TUNJUELITO':'Tunjuelito','USAQUEN':'Usaquén','USME':'Usme'}
ACCW={'BOLIVAR':'Bolívar','ENGATIVA':'Engativá','FONTIBON':'Fontibón','USAQUEN':'Usaquén','CRISTOBAL':'Cristóbal','MARTIRES':'Mártires','NARIÑO':'Nariño','JOSE':'José','MARIA':'María','LOPEZ':'López','PEREZ':'Pérez','GOMEZ':'Gómez','GARCIA':'García','MARQUEZ':'Márquez','SANCHEZ':'Sánchez','JIMENEZ':'Jiménez','RAMIREZ':'Ramírez','MARTINEZ':'Martínez','RODRIGUEZ':'Rodríguez','GONZALEZ':'González','FERNANDEZ':'Fernández','HERNANDEZ':'Hernández','JESUS':'Jesús','BOGOTA':'Bogotá','AMERICAS':'Américas','AMERICA':'América','ANGEL':'Ángel','ANGELES':'Ángeles','BELEN':'Belén','RIO':'Río','CAÑAS':'Cañas','JARDIN':'Jardín','SAN JOSE':'San José','VICTOR':'Víctor','LIBANO':'Líbano','CORDOBA':'Córdoba','PANAMERICANO':'Panamericano','ANDRES':'Andrés','RINCON':'Rincón','CASTILLA':'Castilla','PARAISO':'Paraíso','CANDIDO':'Cándido','TUNAL':'Tunal','ESTACION':'Estación','PRADERA':'Pradera','JULIO':'Julio','MARTIN':'Martín','ALCAZARES':'Alcázares','BELALCAZAR':'Belalcázar','CAMPIN':'Campín','SIMON':'Simón','BOLIVIA':'Bolivia','NUÑEZ':'Núñez','ARBOLEDA':'Arboleda','PIO':'Pío','SAGRADO':'Sagrado','CORAZON':'Corazón','ESPAÑA':'España','QUIROGA':'Quiroga','OLAYA':'Olaya','RESTREPO':'Restrepo','TINTAL':'Tintal','MEXICO':'México','PERU':'Perú','JAPON':'Japón','MARIN':'Marín','INDUSTRIAL':'Industrial','AVIACION':'Aviación','CIUDADELA':'Ciudadela','ORIENTAL':'Oriental','UNION':'Unión','PORTAL':'Portal','PARQUE':'Parque','LAGOS':'Lagos','GALAN':'Galán','RICAURTE':'Ricaurte','SANTA BARBARA':'Santa Bárbara','BARBARA':'Bárbara','CHAPINERO':'Chapinero','LAS':'las','LOS':'los','DEL':'del','DE':'de','LA':'la','EL':'el','Y':'y'}
ROM={'I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII'}
def nice(s):
    out=[]
    for i,w in enumerate(s.strip().split()):
        u=w.upper()
        if u in ROM: out.append(u); continue
        x=ACCW.get(u)
        if x and (i>0 or x[0].isupper()): out.append(x if i>0 else x[:1].upper()+x[1:]); continue
        out.append(w.capitalize())
    return ' '.join(out)
for a in areas: a['b']=LOCN[a['loc']]; a['n']=nice(a['name']); a['rural']=a['typ']==1
# duplicate names inside a localidad: add the cadastral code
dup=collections.Counter((a['b'],a['n']) for a in areas)
for a in areas:
    if dup[(a['b'],a['n'])]>1: a['n']=a['n']+' ('+a['id']+')'
# built floor area 2018 -> 2026 by sector (Catastro manzana codes start with the 6-digit sector code)
v0=collections.Counter();v1=collections.Counter()
for g in glob.glob(R+'var/v2018_*.json'):
    for f in json.load(open(g)).get('features',[]): x=f['attributes']; v0[x['MANCODIGO'][:6]]+=x['AC_M2_MZ_INIC'] or 0
for g in glob.glob(R+'var/v2025_*.json'):
    for f in json.load(open(g)).get('features',[]): x=f['attributes']; v1[x['MANCODIGO'][:6]]+=x['AC_M2_MZ_FIN'] or 0
# second pass: networks seen at three or more sites under one distinctive name, and a misspelt Assemblies of God
NETS=[(r'ASAMBLES? DE DIOS','T','Assemblies of God of Colombia'),(r'INTEGRAL DE RESTAURACION','I','Iglesia Integral de Restauración (own network of sites)'),(r'CENTRO DE ALABANZA OASIS','I','Centro de Alabanza Oasis (own network of sites)'),
 (r'GRAN COMISION','I','La Gran Comisión (own network of sites)'),(r'CIELOS ABIERTOS','I','Ministerio Cielos Abiertos (own network of sites)'),(r'COMUNIDAD CRISTIANA EL RENUEVO','I','Comunidad Cristiana El Renuevo (own network of sites)'),
 (r'TIEMPOS DE GLORIA','I','Iglesia Cristiana Misionera Tiempos de Gloria (own network of sites)'),(r'FILADELFIA','I','Iglesia Cristiana Filadelfia (name shared by several churches; network not confirmed)')]
for c in C:
    if c['g']!='I' or c['dn']: continue
    for rx,f,dn in NETS:
        if re.search(rx,norm(c['n'])): c['g']=f; c['dn']=dn; c['ds']='n'; break
cnt=collections.Counter(c['ai'] for c in C)
def pc(a,b): return None if a is None or not b else 100*a/b
for i,a in enumerate(areas):
    c=a['c'];P=c['TP27_PERSO'];m={}
    m['pop']=P
    m['dens']=P/(a['geom'].area*110300*110570/10000) if P else 0
    b0,b1=v0.get(a['id'],0),v1.get(a['id'],0)
    m['chg']=100*(b1-b0)/b0 if b0>=20000 else None
    ages=[c['TP34_%d_EDA'%k] for k in range(1,10)]; ta=sum(ages)
    m['u20']=pc(ages[0]+ages[1],ta); m['o60']=pc(ages[6]+ages[7]+ages[8],ta)
    st=[c['TP19_EE_E%d'%k] for k in range(1,7)]; ts=sum(st)
    m['s12']=pc(st[0]+st[1],ts); m['s56']=pc(st[4]+st[5],ts)
    ed=c['TP51PRIMAR']+c['TP51SECUND']+c['TP51SUPERI']+c['TP51POSTGR']+c['TP51_13_ED']
    m['lowed']=pc(c['TP51PRIMAR']+c['TP51_13_ED'],ed); m['univ']=pc(c['TP51SUPERI']+c['TP51POSTGR'],ed)
    ni=c['TP19_INTE1']+c['TP19_INTE2']; m['noint']=pc(c['TP19_INTE2'],ni)
    for k in ('u20','o60','s12','s56','lowed','univ','noint'):
        if m[k] is not None and P<50: m[k]=None
    if ts<20: m['s12']=m['s56']=None
    m['ch']=round(10000*cnt[i]/P,2) if P>=100 else None
    ppc,bey=ACC['main'].get(i,(None,None)); m['ppc']=ppc; m['beyond']=bey
    a['m']=m
RES=[i for i,a in enumerate(areas) if a['m']['pop']>=1000]
def fill(k):
    s=collections.defaultdict(lambda:[0,0]); nf=0
    for i in RES:
        v=areas[i]['m'][k]
        if v is not None: s[areas[i]['b']][0]+=v*areas[i]['m']['pop']; s[areas[i]['b']][1]+=areas[i]['m']['pop']
    for i in RES:
        if areas[i]['m'][k] is None: areas[i]['m'][k+'_f']=s[areas[i]['b']][0]/s[areas[i]['b']][1]; nf+=1
    return nf
print('ranked',len(RES),'filled s12',fill('s12'),'lowed',fill('lowed'),'chg missing',sum(1 for i in RES if areas[i]['m']['chg'] is None))
def val(i,k):
    m=areas[i]['m']; return m[k] if m[k] is not None else m.get(k+'_f')
def prank(v):
    v=np.array(v,float); o=v.argsort(kind='mergesort'); r=np.empty(len(v)); r[o]=np.arange(len(v))
    for x in np.unique(v):
        k=np.where(v==x)[0]
        if len(k)>1: r[k]=r[k].mean()
    return 100*r/(len(v)-1)
def parts(acc='main',need='s12'):
    pd=prank([val(i,'s12') for i in RES]) if need=='s12' else prank([val(i,'lowed') for i in RES]) if need=='lowed' else (prank([val(i,'s12') for i in RES])+prank([val(i,'lowed') for i in RES]))/2
    pp=prank([(ACC[acc][i][0] if ACC[acc].get(i) and ACC[acc][i][0] is not None else 1e9) for i in RES])
    pg=prank([(areas[i]['m']['chg'] if areas[i]['m']['chg'] is not None else 0) for i in RES])
    return np.vstack([pd,pp,pg]).T
P=parts(); S=P.mean(1)
def ranks(s): o=(-s).argsort(kind='mergesort'); r=np.empty(len(s),int); r[o]=np.arange(1,len(s)+1); return r
rk=ranks(S)
rng=np.random.default_rng(20261223); Wt=rng.dirichlet([1,1,1],1000)
RK=np.array([ranks(P@w) for w in Wt]); lo=np.percentile(RK,5,axis=0).astype(int); hi=np.percentile(RK,95,axis=0).astype(int)
top5=len(RES)//5; robust=(RK<=top5).mean(0)>=.95
from scipy.stats import spearmanr
K15=max(1,round(len(RES)*.15))
def cmp(s2):
    r2=ranks(s2); return [round(float(spearmanr(S,s2)[0]),3),int(len(set(np.where(rk<=K15)[0])&set(np.where(r2<=K15)[0])))]
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1)),'Need = lower education':cmp(parts(need='lowed').mean(1)),'Need = both measures':cmp(parts(need='both').mean(1))}
drop={'Without strata 1–2':cmp(P[:,[1,2]].mean(1)),'Without residents per church':cmp(P[:,[0,2]].mean(1)),'Without growth':cmp(P[:,[0,1]].mean(1))}
print('K15',K15,sens,drop,'robust',int(robust.sum()))
for j,i in enumerate(RES):
    areas[i]['m']['gap']=round(float(S[j]),1); areas[i]['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in P[j]]]; areas[i]['cc']='l' if robust[j] else ''
def simp(g,t=0.00006):
    g=g.simplify(t,preserve_topology=True); js=mapping(g)
    def rnd(c):
        if isinstance(c[0],(float,int)): return [round(c[0],5),round(c[1],5)]
        return [rnd(x) for x in c]
    return dict(type=js['type'],coordinates=rnd(js['coordinates']))
KEYS=['pop','dens','chg','u20','o60','s12','s56','lowed','univ','noint','ch','ppc','beyond','gap']
feats=[]
for i,a in enumerate(areas):
    m=a['m']; mm={}
    for k in KEYS:
        v=m.get(k); mm[k]=[None if v is None else round(float(v),2),None,1]
        if v is None and m.get(k+'_f') is not None: mm[k]=[round(m[k+'_f'],2),None,1,'c']
    p=dict(id=a['id'],n=a['n'],b=a['b'],r=a['b'],res=m['pop']>=100,m=mm,cc=a.get('cc',''),ru=1 if a['rural'] else 0)
    if a.get('gr'): p['gr']=a['gr']
    feats.append(dict(type='Feature',properties=p,geometry=simp(a['geom'])))
byc=collections.defaultdict(list)
for a in areas: byc[a['b']].append(a['geom'])
boro=[]
for n,gs in sorted(byc.items()):
    u=unary_union(gs).buffer(0.00001).buffer(-0.00001); c=u.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=n,c=[round(c.y,4),round(c.x,4)]),geometry=simp(u,0.0002)))
# ---------- churches
FN={k:(en,es,col) for k,en,es,col in FAM}
TRAD={'C':'Catholic','O':'Orthodox and Eastern'}
def web(u):
    u=(u or '').strip().lower()
    if not u: return ''
    u=re.sub(r'^https?://','',u).rstrip('/'); dom=u.split('/')[0]
    if not re.fullmatch(r'[a-z0-9-]+(\.[a-z0-9-]+)+',dom) or dom.split('.')[-1] not in ('com','org','net','co','church','info','site','app','tv','me','io','edu'): return ''
    return 'https://'+u
cong=[]
for k,c in enumerate(sorted(C,key=lambda c:norm(c['n']))):
    a=areas[c['ai']]
    cong.append(dict(id='B%04d'%(k+1),n=re.sub(r'^\d+\.\s+','',c['n']),rs='',g=c['g'],fm=FN[c['g']][0],ff=FN[c['g']][1],dn=c['dn'],ds=c['ds'],a=c['a'],z='',b=a['b'],nt=a['n'],ni=a['id'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=web(c['w']),t=TRAD.get(c['g'],'Protestant and evangelical'),tb='name',ti=c['ti'],sr=c['srcs'],lt=c['lt'],ch=c['ch'],y=''))
# ---------- transport
def pt(f):
    c=f['geometry']['coordinates']
    while isinstance(c[0],list): c=c[0]
    return c[0],c[1]
def gj(f): return json.load(open(R+f))['features']
lines=[]
def segs(g):
    g=shape(g); gs=[g] if g.geom_type=='LineString' else list(g.geoms)
    return [[[round(x,5),round(y,5)] for x,y in s.simplify(0.00003).coords] for s in gs]
tm={'n':'TransMilenio','c':'#c1121f','m':'BRT','g':[]}
for f in gj('tm_troncal.geojson'): tm['g']+=segs(f['geometry'])
O=pickle.load(open(W+'osm.pkl','rb'))
cab={'n':'TransMiCable','c':'#00a19a','m':'CABLE','g':[]}
for wid,cs,t in O['lines']:
    if t.get('aerialway') in('gondola','cable_car') and 'Monserrate' not in t.get('name','') : cab['g'].append([[lo,la] for la,lo in cs])
m1={'n':'Metro Line 1 (under construction)','c':'#e8890c','m':'METRO','g':[]}
for f in gj('metro_l1.geojson'): m1['g']+=segs(f['geometry'])
lines=[l for l in (tm,cab) if l['g']]
st=[]
for f in gj('tm_est.geojson')+gj('tm_portal.geojson'):
    x,y=pt(f); n=f['properties']['ETRNOMBRE']; n=nice(n) if n.upper()==n else n
    st.append([round(y,5),round(x,5),n,'TransMilenio',1])
for la,lo,t in O['st']:
    if t.get('aerialway')=='station' and t.get('name') and 'Monserrate' not in t.get('name',''): st.append([round(la,5),round(lo,5),t['name'],'TransMiCable',0])
hs=[]
for f in gj('metro_est.geojson'):
    x,y=pt(f); p=f['properties']
    n=re.sub(r'^Estación \d+\s*-\s*','',p['NOMBRE']).strip().replace('Jimenez','Jiménez')
    k=sum(1 for c in cong if dist(c['la'],c['lo'],y,x)<=500)
    hs.append([round(y,5),round(x,5),n,'Metro Line 1',0,'','',k])
D=dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=[[k,en,col] for k,en,es,col in FAM],fames=[[k,es,col] for k,en,es,col in FAM],cong=cong,lay=dict(lines=lines+[m1],st=st,hs=hs,sch=[]),gap=dict(n=len(RES),k=K15,sens=sens,drop=drop),acc=dict(det=float(open(W+'detour.txt').read()),**{k:v for k,v in ACC.items() if k.startswith('b_')}))
json.dump(D,open(W+'D.json','w'),ensure_ascii=False,separators=(',',':'))
print('cong',len(cong),'areas',len(feats),'boro',len(boro),'st',len(st),'hs',len(hs),[(h[2],h[7]) for h in hs][:16],'size',len(json.dumps(D,separators=(',',':'),ensure_ascii=False))//1024,'KB')
top=sorted([a for a in areas if a.get('gr')],key=lambda a:a['gr'][0])[:15]
for a in top: print(a['gr'],a['n'],'|',a['b'],a['m']['pop'],round(a['m']['ppc'] or 0),a['m']['s12'] and round(a['m']['s12']),a['m']['chg'] and round(a['m']['chg']))
pickle.dump(areas,open(W+'areas_final.pkl','wb'))
