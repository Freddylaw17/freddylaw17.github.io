import json,re,collections,pickle,numpy as np,math,unicodedata,csv
import geopandas as gpd,pandas as pd
from shapely.geometry import mapping,Point,shape
from shapely.ops import unary_union
from scipy.stats import spearmanr
def nz(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().upper().replace("'",'').strip()
Dg=gpd.read_file('raw/SP_distritos.gpkg');Dg=Dg[Dg.CD_MUN=='3550308'].reset_index(drop=True)
gs=json.load(open('raw/gs_distrito_municipal.json'))['features'];sub=json.load(open('raw/gs_subprefeitura.json'))['features']
SUBN={f['properties']['cd_identificador_subprefeitura']:f['properties']['nm_subprefeitura'] for f in sub}
TT=lambda s:' '.join(w if w in ('de','da','do','dos','das','e') else w[:1].upper()+w[1:] for w in s.lower().split())
d2s={};d2r={}
for f in gs:
    p=f['properties'];d2s[nz(p['nm_distrito_municipal'])]=SUBN[p['cd_identificador_subprefeitura']];d2r[nz(p['nm_distrito_municipal'])]=p['nm_regiao_05']
FIX={'MOOCA':'MOOCA','SE':'SE'}
SUBFIX={'CASA VERDE-CACHOEIRINHA':'Casa Verde/Cachoeirinha','FREGUESIA-BRASILANDIA':'Freguesia/Brasilândia','JACANA-TREMEMBE':'Jaçanã/Tremembé','PERUS':'Perus/Anhanguera','PIRITUBA-JARAGUA':'Pirituba/Jaraguá','SANTANA-TUCURUVI':'Santana/Tucuruvi','VILA MARIA-VILA GUILHERME':'Vila Maria/Vila Guilherme','ARICANDUVA-FORMOSA-CARRAO':'Aricanduva/Formosa/Carrão','CIDADE ADEMAR':'Cidade Ademar','CIDADE TIRADENTES':'Cidade Tiradentes','ERMELINO MATARAZZO':'Ermelino Matarazzo','GUAIANASES':'Guaianases','ITAIM PAULISTA':'Itaim Paulista','ITAQUERA':'Itaquera','PENHA':'Penha','SAO MATEUS':'São Mateus','SAO MIGUEL':'São Miguel','SAPOPEMBA':'Sapopemba','VILA PRUDENTE':'Vila Prudente','MOOCA':'Mooca','SE':'Sé','BUTANTA':'Butantã','LAPA':'Lapa','PINHEIROS':'Pinheiros','CAMPO LIMPO':'Campo Limpo','CAPELA DO SOCORRO':'Capela do Socorro','IPIRANGA':'Ipiranga','JABAQUARA':'Jabaquara','M BOI MIRIM':"M'Boi Mirim",'PARELHEIROS':'Parelheiros','SANTO AMARO':'Santo Amaro','VILA MARIANA':'Vila Mariana'}
def subname(s):
    k=nz(s).replace('/', '-')
    return SUBFIX.get(k,TT(s))
REG={'Centro':'Centre','Norte':'North','Sul':'South','Leste':'East','Oeste':'West'}
# district attributes
B=pd.read_csv('raw/dist/Agregados_por_distritos_basico_BR.csv',sep=';',encoding='latin1',dtype=str);B=B[B.CD_MUN=='3550308']
DM=pd.read_csv('raw/dist/Agregados_por_distritos_demografia_BR.csv',sep=';',encoding='latin1',dtype=str).set_index('CD_DIST')
CR=pd.read_csv('raw/dist/Agregados_por_distritos_cor_ou_raca_BR.csv',sep=';',encoding='latin1',dtype=str).set_index('CD_DIST')
RD=pd.read_csv('raw/dist/Agregados_por_distritos_renda_responsavel_BR.csv',sep=';',encoding='latin1',dtype=str).set_index('CD_DIST')
num=lambda x:float(str(x).replace('.','').replace(',','.')) if str(x) not in ('X','.','nan','') else None
p10={r['D1C']:int(r['V']) for r in json.load(open('raw/pop2010.json'))[1:]}
S=gpd.read_file('raw/SP_setores.gpkg',columns=['CD_SETOR','CD_MUN','CD_DIST','CD_FCU','v0001'],ignore_geometry=True);S=S[S.CD_MUN=='3550308']
S['v0001']=S.v0001.fillna(0).astype(float)
fav=S[S.CD_FCU.notna()&(~S.CD_FCU.isin(['','.']))].groupby('CD_DIST').v0001.sum()
A=[]
for _,r in Dg.iterrows():
    c=r.CD_DIST;pop=int(r.v0001);dm=DM.loc[c];cr=CR.loc[c];rd=RD.loc[c]
    tot=num(dm['V01006']);u15=sum(num(dm[v]) for v in ['V01031','V01032','V01033']);o60=num(dm['V01040'])+num(dm['V01041'])
    ppd=(num(cr['V01318'])+num(cr['V01320']))/sum(num(cr[v]) for v in ['V01317','V01318','V01319','V01320','V01321'])
    chg=100*((pop/p10[c])**(1/12)-1)
    k=nz(r.NM_DIST);sp=d2s.get(k);rg=d2r.get(k)
    A.append(dict(id=c,name=r.NM_DIST,b=subname(sp),r=REG[rg],g=r.geometry,pop=pop,u15=100*u15/tot,o60=100*o60/tot,pp=100*ppd,chg=chg,inc=num(rd['V06006']),incm=num(rd['V06004']),fav=100*fav.get(c,0)/pop,area=float(r.AREA_KM2.replace(',','.')) if isinstance(r.AREA_KM2,str) else float(r.AREA_KM2)))
print('districts',len(A),'pop',sum(a['pop'] for a in A),[a['name'] for a in A if a['b'] is None])
# access per district
AC=pickle.load(open('work/access.pkl','rb'))
dist_of_home=np.array([s[:9] for s in AC['setor']])
acc={}
for L in (800,1200,1600):
    Anode=AC['A%d'%L][AC['node_of_home']];cov=AC['cov%d'%L][AC['node_of_home']];w=AC['wt']
    df=pd.DataFrame(dict(d=dist_of_home,w=w,a=w*Anode,c=w*cov)).groupby('d').sum()
    acc[L]={i:dict(ppc=(row.w/row.a if row.a>0 else None),beyond=100*(1-row.c/row.w) if row.w>0 else None) for i,row in df.iterrows()}
def pct(vals):
    v=np.array(vals,float);o=v.argsort();r=np.empty(len(v));r[o]=np.arange(len(v))
    for x in set(v.tolist()):
        m=v==x;r[m]=r[m].mean()
    return 100*r/(len(v)-1)
R=[a for a in A if a['pop']>=1000]
def parts(L):
    ppc=[acc[L][a['id']]['ppc'] if acc[L][a['id']]['ppc'] is not None else 1e9 for a in R]
    return np.vstack([pct([-a['incm'] for a in R]),pct(ppc),pct([a['chg'] for a in R])]).T
Pm=parts(1200);score=Pm.mean(1)
def ranks(s): o=(-s).argsort(kind='stable');r=np.empty(len(s),int);r[o]=np.arange(1,len(s)+1);return r
rk=ranks(score);n=len(R);K=round(0.15*n);top5=n/5
rng=np.random.default_rng(20261223);Wt=rng.dirichlet([1,1,1],1000)
RR=np.array([ranks(Pm@w) for w in Wt]);lo=np.percentile(RR,5,axis=0).round().astype(int);hi=np.percentile(RR,95,axis=0).round().astype(int);robust=(RR<=top5).mean(0)>=0.95
def cmp(s2): r2=ranks(s2);return [round(float(spearmanr(score,s2)[0]),3),int(len(set(np.where(rk<=K)[0])&set(np.where(r2<=K)[0])))]
# alternative need: favela share
Pf=np.vstack([pct([a['fav'] for a in R]),Pm[:,1],Pm[:,2]]).T
sens={'Walk limit 10 minutes (800 m)':cmp(parts(800).mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts(1600).mean(1)),'Need measured by residents in favelas instead of income':cmp(Pf.mean(1))}
drop={'Without need':cmp(Pm[:,[1,2]].mean(1)),'Without residents per church':cmp(Pm[:,[0,2]].mean(1)),'Without growth':cmp(Pm[:,[0,1]].mean(1))}
GR={a['id']:i for i,a in enumerate(R)};print('ranked',n,'K',K,'robust',robust.sum(),sens,drop)
# churches
C=pickle.load(open('work/sp_churches.pkl','rb'))
pts=collections.Counter(c['dist'] for c in C)
def r2(x,d=2): return None if x is None else round(float(x),d)
NT=[]
def rnd(o):
    if isinstance(o,float): return round(o,5)
    if isinstance(o,(list,tuple)): return [rnd(x) for x in o]
    if isinstance(o,dict): return {k:rnd(v) for k,v in o.items()}
    return o
for a in A:
    i=a['id'];ac=acc[1200].get(i,{'ppc':None,'beyond':None})
    m={'pop':[a['pop'],None,1],'chg':[r2(a['chg']),None,1],'u15':[r2(a['u15']),None,1],'o65':[r2(a['o60']),None,1],'etr':[r2(a['pp']),None,1],
       'sa':[r2(a['fav'],1),None,1],'med':[int(round(a['inc'])) if a['inc'] else None,None,1],'pov':[int(round(a['incm'])) if a['incm'] else None,None,1],
       'ch':[r2(1e4*pts[i]/a['pop']) if a['pop']>=100 else None,None,1],'ppc':[r2(ac['ppc'],0),None,1],'beyond':[r2(ac['beyond'],1),None,1],'gap':[None,None,1]}
    p=dict(id=i,n=a['name'],b=a['b'],r=a['r'],cm='São Paulo',cy='BR',res=a['pop']>=100,m=m,cc='')
    if i in GR:
        j=GR[i];m['gap'][0]=r2(score[j],1);p['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in Pm[j]]];p['cc']='l' if robust[j] else ''
    NT.append({'type':'Feature','properties':p,'geometry':rnd(json.loads(json.dumps(mapping(a['g'].simplify(0.0002,preserve_topology=True)))))})
BO=[]
for b in sorted(set(a['b'] for a in A)):
    g=unary_union([a['g'] for a in A if a['b']==b]).buffer(0.0003).buffer(-0.0003).simplify(0.0003,preserve_topology=True);c=g.representative_point()
    BO.append({'type':'Feature','properties':{'n':b,'c':[round(c.y,4),round(c.x,4)]},'geometry':rnd(json.loads(json.dumps(mapping(g))))})
FAM=[('C','Catholic','Católica','#b23a3a'),('O','Orthodox and Eastern','Ortodoxa e oriental','#8a6d1f'),('E','Anglican','Anglicana','#7d3c98'),('L','Lutheran','Luterana','#2f6fb0'),
('P','Presbyterian, Reformed and Congregational','Presbiteriana, reformada e congregacional','#0f7c86'),('W','Methodist and Wesleyan','Metodista e wesleyana','#a05a2c'),('B','Baptist','Batista','#d2691e'),
('D','Adventist','Adventista','#5d7a1f'),('K','Christian Congregation in Brazil','Congregação Cristã no Brasil','#1f5f8b'),('G','Assemblies of God','Assembleias de Deus','#e0a020'),
('T','Other Pentecostal','Outras pentecostais','#c2185b'),('N','Neo-Pentecostal','Neopentecostais','#6a1b9a'),('F','Other evangelical churches','Outras igrejas evangélicas','#2e8b57'),('I','Evangelical, network not recorded','Evangélica, rede não registrada','#455a64')]
NETPT={'Ministry of Belém':'Ministério do Belém','Madureira':'Madureira','Ministry of Brás':'Ministério do Brás','Ministry of Perus':'Ministério de Perus','Ministry of Ipiranga':'Ministério do Ipiranga','Vitória em Cristo (ADVEC)':'Vitória em Cristo (ADVEC)','Ministry of Santo Amaro':'Ministério de Santo Amaro','ADCEM':'ADCEM','Paulistana':'Paulistana','Ágape':'Ágape','Missão':'Missão','Ministry of Ferreira':'Ministério Ferreira',
'Universal Church of the Kingdom of God':'Igreja Universal do Reino de Deus','International Church of the Grace of God':'Igreja Internacional da Graça de Deus','World Church of the Power of God':'Igreja Mundial do Poder de Deus','Renascer em Cristo':'Renascer em Cristo','Sara Nossa Terra':'Sara Nossa Terra','Bola de Neve':'Bola de Neve','Apostolic Church Fonte da Vida':'Igreja Apostólica Fonte da Vida','Paz e Vida':'Paz e Vida','Verbo da Vida':'Verbo da Vida','Videira':'Videira','Lagoinha':'Lagoinha','Nova Vida':'Nova Vida','Plenitude do Trono de Deus':'Plenitude do Trono de Deus','Comunidade da Graça':'Comunidade da Graça','Casa do Oleiro':'Casa do Oleiro','Zoe':'Zoe','Hillsong':'Hillsong',
'Foursquare Gospel (Quadrangular)':'Evangelho Quadrangular','Deus é Amor':'Deus é Amor','O Brasil para Cristo':'O Brasil para Cristo','Christian Church Maranata':'Igreja Cristã Maranata','Avivamento Bíblico':'Avivamento Bíblico','Casa da Bênção':'Casa da Bênção','Church of God of Prophecy':'Igreja de Deus da Profecia','Church of God in Brazil':'Igreja de Deus no Brasil','Sinos de Belém':'Sinos de Belém','Deus é Fiel':'Deus é Fiel','Novo Tempo':'Novo Tempo',
'First Baptist / Brazilian Baptist Convention':'Primeira Igreja Batista / Convenção Batista Brasileira','National Baptist Convention':'Convenção Batista Nacional','Renewed Baptist':'Batista Renovada','Independent Baptist':'Batista Independente','Regular Baptist':'Batista Regular','Bible Baptist':'Batista Bíblica',
'Presbyterian Church of Brazil':'Igreja Presbiteriana do Brasil','Independent Presbyterian Church':'Igreja Presbiteriana Independente','Renewed Presbyterian Church':'Igreja Presbiteriana Renovada','Conservative Presbyterian Church':'Igreja Presbiteriana Conservadora','Congregational':'Congregacional',
'Wesleyan Methodist':'Metodista Wesleyana','Free Methodist':'Metodista Livre','Church of the Nazarene':'Igreja do Nazareno','Salvation Army':'Exército de Salvação','Methodist Church in Brazil':'Igreja Metodista',
'Adventist Church of Promise':'Igreja Adventista da Promessa','Seventh-day Adventist':'Igreja Adventista do Sétimo Dia','Evangelical Church of the Lutheran Confession in Brazil (IECLB)':'IECLB','Evangelical Lutheran Church of Brazil (IELB)':'IELB','Episcopal Anglican Church of Brazil':'Igreja Episcopal Anglicana do Brasil','Christian Congregation in Brazil':'Congregação Cristã no Brasil'}
used={c['g'] for c in C};FAM=[f for f in FAM if f[0] in used]
DI={a['id']:k for k,a in enumerate(A)}
NETS=sorted({c['net'] for c in C if c['net']});NI={x:k+1 for k,x in enumerate(NETS)}
CEN=sorted({c['cen'] for c in C if c['cen']});CI={x:k+1 for k,x in enumerate(CEN)}
PCODE=lambda c:'building' if c['osm'].startswith('w') else ('census' if c['ti']=='c' and c['geo']=='1' else ('censusa' if c['ti']=='c' else ('osm' if c['ti']=='o' else 'listing')))
LANG=[(r'COREAN|KOREAN|\bHAN ?IN\b|한','Korean'),(r'JAPONES|NIKKEI|NIHON|JAPAN|日本','Japanese'),(r'CHINES|CHINESA|TAIWAN|華|华','Chinese'),(r'HISPAN|BOLIVIAN|LATINO|IGLESIA|ESPANHOL|ESPAÑOL|PERUAN|PARAGUAI','Spanish'),(r'ARMENI','Armenian'),(r'ARABE|LIBAN|MARONIT|MELQUIT|ANTIOQUI|SIRIA','Arabic'),(r'ALEMA|DEUTSCH|GERMAN','German'),(r'ITALIAN','Italian'),(r'HUNGAR','Hungarian'),(r'UCRANI','Ukrainian'),(r'ORTODOXA RUSSA|IGREJA RUSSA|BIELO ?RUSS|RUSSIAN','Russian'),(r'\bGREGA\b|\bGREGO\b|GREEK','Greek'),(r'LITUAN','Lithuanian'),(r'LETON|LATVI','Latvian'),(r'POLON','Polish'),(r'HAITI','Haitian'),(r'AFRICAN|ANGOLA|CONGO|NIGERIA','African'),(r'\bENGLISH\b|INTERNATIONAL CHURCH|\bCOMMUNITY CHURCH\b','English'),(r'COPT','Coptic'),(r'INDIGENA|GUARANI','Indigenous')]
LNAMES=[l for _,l in LANG]
def langs(*xs):
    t=' '.join(nz(x) for x in xs if x)+' '+' '.join(x for x in xs if x)
    return [k for k,(p,l) in enumerate(LANG) if re.search(p,t)]
CO=[];C.sort(key=lambda c:(c['n'].lower(),c['dist'],c['la']))
for k,c in enumerate(C):
    w=c['w'] or ''
    if w and not w.startswith('http'): w='https://'+w
    # privacy: no messaging links (they carry phone numbers), no mail domains, no short links whose target is unknown
    if re.search(r'wa\.me|whats|tel:|mailto|gmail|hotmail|yahoo|outlook|live\.com|bit\.ly|\d{8,}',w,re.I): w=''
    CO.append([c['n'],c['g'],NI.get(c['net'],0),CI.get(c['cen'],0),c['a'],c['cep'],DI[c['dist']],int(round(c['la']*1e5)),int(round(c['lo']*1e5)),PCODE(c),w,c['ti'],c['osm'],1 if c['kby'] else 0,langs(c['n'],c['cen'])])
# layers
lines=[]
COL={'AZUL':'#0455A1','VERDE':'#007E5E','VERMELHA':'#EE372F','AMARELA':'#FFD400','LILAS':'#9B3894','PRATA':'#A9A9A9','OURO':'#B8860B','RUBI':'#A80044','DIAMANTE':'#9E9E9E','ESMERALDA':'#00A88E','TURQUESA':'#0A83BA','CORAL':'#F1855A','SAFIRA':'#1F3D94','JADE':'#00A86B'}
segs=[]
for f in ['gs_linha_metro','gs_linha_trem']:
    for x in json.load(open('raw/'+f+'.json'))['features']:
        g=shape(x['geometry']).simplify(0.0002);nm=x['properties']['nm_linha_metro_trem']
        gs_=[g] if g.geom_type=='LineString' else list(g.geoms)
        segs.append((nm,'METRO' if 'metro' in f else 'RAIL',[[[round(p[0],5),round(p[1],5)] for p in s.coords] for s in gs_]))
for nm in sorted(set(s[0] for s in segs)):
    mk=[s[1] for s in segs if s[0]==nm][0]
    lines.append({'n':TT(nm.replace('LILAS','LILÁS'))+(' line (Metro)' if mk=='METRO' else ' line (CPTM / ViaMobilidade trains)'),'c':COL.get(nm,'#3d3d3d'),'m':mk,'g':sum([s[2] for s in segs if s[0]==nm],[])})
CITY=unary_union([a['g'] for a in A]).buffer(0.01)
st=[];seen=set()
for f,typ in [('gs_estacao_metro','Metro'),('gs_estacao_trem','Train')]:
    for x in json.load(open('raw/'+f+'.json'))['features']:
        p=x['properties'];lo,la=x['geometry']['coordinates'][:2]
        if not CITY.contains(Point(lo,la)) or p.get('tx_situacao_metro_trem','OPERANDO')!='OPERANDO': continue
        nm=TT(p['nm_estacao_metro_trem']);key=(nm,typ)
        if key in seen: continue
        seen.add(key);st.append([round(la,5),round(lo,5),nm,typ+' · '+TT(p['nm_linha_metro_trem'] or ''),1])
print('lines',[(l['n'],len(l['g'])) for l in lines],'stations',len(st))
D=dict(nta={'type':'FeatureCollection','features':NT},boro=BO,fam=[[f[0],f[1],f[3]] for f in FAM],famfr=[[f[0],f[2],f[3]] for f in FAM],
  nets=[[x,NETPT.get(x,x)] for x in NETS],langs=LNAMES,cens=CEN,cc=CO,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=n,k=K,sens=sens,drop=drop),
  meta=dict(pop=sum(a['pop'] for a in A),nC=len(C),nc=sum(c['ti']=='c' for c in C),no=sum(c['ti']=='o' for c in C),nv=sum(c['ti']=='v' for c in C)))
json.dump(D,open('work/D.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print('D',os.path.getsize('work/D.json')//1024,'KB')
pickle.dump(dict(A=[{k:v for k,v in a.items() if k!='g'} for a in A],acc=acc),open('work/areas.pkl','wb'))
for f in sorted([f for f in NT if 'gr' in f['properties']],key=lambda f:f['properties']['gr'][0])[:15]:
    p=f['properties'];print(p['gr'],p['n'],p['b'],p['m']['pop'][0],p['m']['med'][0],p['m']['ppc'][0],p['m']['chg'][0],p['cc'])
