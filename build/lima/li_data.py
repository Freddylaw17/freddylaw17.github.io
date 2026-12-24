# Build D.json for the Lima map: 400 m hexagon pieces with measures + Gap Index, 50 districts, churches, transport.
import pickle,json,math,collections,numpy as np,re,sys
sys.path.insert(0,'/tmp/li/build')
from shapely.geometry import mapping,shape,Point
from churches import FAM,norm,dist
W='/tmp/li/work/';R='/tmp/li/raw/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']; DS=A['dist']; DD={d['u']:d for d in DS}
C=pickle.load(open(W+'cong.pkl','rb')); ACC=pickle.load(open(W+'access.pkl','rb'))
POV=json.load(open(W+'pov2018.json'))
# district measures
for d in DS:
    cp=d['cp']; m={}
    if cp['p17']: m['chg']=100*(cp['p25']-cp['p17'])/cp['p17']
    else:  # Punta Hermosa and Punta Negra: boundary moved between censuses, so growth is for the two together
        a=DD['150126']['cp'];b=DD['150127']['cp']; s17=sum(x[1] for x in a['Age Groups'])+sum(x[1] for x in b['Age Groups']); m['chg']=100*(a['p25']+b['p25']-s17)/s17
    ag=dict((k,v) for k,v in cp['Age Groups']); ta=sum(ag.values())
    m['u15']=100*ag['0-14 years']/ta; m['o65']=100*ag['65+ years']/ta
    r=cp['rel']; tr=sum(r.values())
    m['cath']=100*r['Catholics']/tr; m['evan']=100*r['Evangelicals']/tr; m['norel']=100*r['No religion']/tr; m['othrel']=100*r['Other religion']/tr
    eg=dict((k,v) for k,v in cp['Ethnic Group (A12+)']); te=sum(eg.values())
    m['quech']=100*(eg.get('Quechua',0)+eg.get('Aymara',0))/te
    p=POV[d['u']]; m['pov']=(p['lo']+p['hi'])/2; m['povlo']=p['lo']; m['povhi']=p['hi']
    d['m']=m
# hex names: nearest OpenStreetMap neighbourhood within 1.2 km, else the district; duplicates inside a district get a number
for a in areas:
    if a['nd']>1200: a['n']=a['b']+', outer area'
dup=collections.Counter((a['u'],a['n']) for a in areas); k2=collections.Counter()
for a in sorted(areas,key=lambda a:-a['pop']):
    key=(a['u'],a['n'])
    if dup[key]>1: k2[key]+=1; a['nn']=a['n']+' ('+str(k2[key])+')'
    else: a['nn']=a['n']
# churches without a populated hexagon: nearest hexagon in the same district
for c in C:
    if c['ai'] is None:
        best=min((i for i,a in enumerate(areas) if a['b']==c['dist']),key=lambda i:dist(areas[i]['la'],areas[i]['lo'],c['la'],c['lo']))
        c['ai']=best; c['p']=c['p']
cnt=collections.Counter(c['ai'] for c in C)
for i,a in enumerate(areas):
    P=a['pop']; dm=DD[a['u']]['m']; m={}
    m['pop']=P; m['dens']=P/(a['geom'].area*109000*110570/10000) if P else 0
    for k in ('chg','u15','o65','pov','cath','evan','norel','quech'): m[k]=dm[k]
    m['ch']=round(10000*cnt[i]/P,2) if P>=500 else None
    ppc,bey=ACC['main'].get(i,(None,None)); m['ppc']=ppc; m['beyond']=bey
    a['m']=m
RES=[i for i,a in enumerate(areas) if a['m']['pop']>=1000]
def prank(v):
    v=np.array(v,float); o=v.argsort(kind='mergesort'); r=np.empty(len(v)); r[o]=np.arange(len(v))
    for x in np.unique(v):
        k=np.where(v==x)[0]
        if len(k)>1: r[k]=r[k].mean()
    return 100*r/(len(v)-1)
def parts(acc='main',need='pov'):
    pd=prank([areas[i]['m']['pov'] for i in RES]) if need=='pov' else prank([areas[i]['m']['quech'] for i in RES]) if need=='quech' else (prank([areas[i]['m']['pov'] for i in RES])+prank([areas[i]['m']['quech'] for i in RES]))/2
    pp=prank([(ACC[acc][i][0] if ACC[acc].get(i) and ACC[acc][i][0] is not None else 1e9) for i in RES])
    pg=prank([areas[i]['m']['chg'] for i in RES])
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
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1)),'Need = Quechua or Aymara self-identification':cmp(parts(need='quech').mean(1)),'Need = both measures':cmp(parts(need='both').mean(1))}
drop={'Without poverty':cmp(P[:,[1,2]].mean(1)),'Without residents per church':cmp(P[:,[0,2]].mean(1)),'Without growth':cmp(P[:,[0,1]].mean(1))}
print('ranked',len(RES),'K15',K15,sens,drop,'robust',int(robust.sum()))
for j,i in enumerate(RES):
    areas[i]['m']['gap']=round(float(S[j]),1); areas[i]['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in P[j]]]; areas[i]['cc']='l' if robust[j] else ''
def simp(g,t=0.00004):
    g=g.simplify(t,preserve_topology=True); js=mapping(g)
    def rnd(c):
        if isinstance(c[0],(float,int)): return [round(c[0],5),round(c[1],5)]
        return [rnd(x) for x in c]
    return dict(type=js['type'],coordinates=rnd(js['coordinates']))
KEYS=['pop','dens','chg','u15','o65','pov','cath','evan','norel','quech','ch','ppc','beyond','gap']
feats=[]
for i,a in enumerate(areas):
    m=a['m']; mm={}
    for k in KEYS:
        v=m.get(k); mm[k]=[None if v is None else round(float(v),2),None,1]
    p=dict(id=a['id'],n=a['nn'],b=a['b'],r=a['prov'],res=m['pop']>=100,m=mm,cc=a.get('cc',''),ru=0)
    if a.get('gr'): p['gr']=a['gr']
    feats.append(dict(type='Feature',properties=p,geometry=simp(a['geom'])))
boro=[]
for d in sorted(DS,key=lambda d:norm(d['n'])):
    c=d['g'].representative_point()
    boro.append(dict(type='Feature',properties=dict(n=d['n'],c=[round(c.y,4),round(c.x,4)],u=d['u'],prov=d['prov'],m={k:round(v,2) for k,v in d['m'].items()},p25=d['cp']['p25'],p17=d['cp']['p17'] or sum(x[1] for x in d['cp']['Age Groups'])),geometry=simp(d['g'],0.0002)))
FN={k:(en,es,col) for k,en,es,col in FAM}
TRAD={'C':'Catholic','O':'Orthodox and Eastern'}
def web(u):
    u=(u or '').strip().lower()
    if not u: return ''
    u=re.sub(r'^https?://','',u).rstrip('/'); dom=u.split('/')[0]
    if not re.fullmatch(r'[a-z0-9-]+(\.[a-z0-9-]+)+',dom) or dom.split('.')[-1] not in ('com','org','net','pe','church','info','site','app','tv','me','io','edu'): return ''
    return 'https://'+u
cong=[]
for k,c in enumerate(sorted(C,key=lambda c:norm(c['n']))):
    a=areas[c['ai']]
    cong.append(dict(id='L%04d'%(k+1),n=re.sub(r'^\d+\.\s+','',c['n']),rs='',g=c['g'],fm=FN[c['g']][0],ff=FN[c['g']][1],dn=c['dn'],ds=c['ds'],a=c['a'],z='',b=c['dist'],nt=a['nn'],ni=a['id'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=web(c['w']),t=TRAD.get(c['g'],'Protestant and evangelical'),tb='name',ti=c['ti'],sr=c['srcs'],lt=c['lt'],ch=c['ch'],y=''))
# transport (OpenStreetMap)
O=pickle.load(open(W+'osm.pkl','rb'))
m1={'n':'Metro Line 1','c':'#1f9e48','m':'METRO','g':[]}; m2={'n':'Metro Line 2 (first section open)','c':'#e8890c','m':'METRO','g':[]}; mp={'n':'Metropolitano (BRT)','c':'#c1121f','m':'BRT','g':[]}
for wid,cs,t in O['lines']:
    nm=t.get('name','')
    seg=[[lo,la] for la,lo in cs]
    if t.get('railway')=='subway': (m2 if '2' in nm else m1)['g'].append(seg)
    elif t.get('highway')=='busway' and 'Metropolitano' in nm: mp['g'].append(seg)
st=[]
for la,lo,t in O['st']:
    if t.get('station')=='subway' or 'Línea 1' in t.get('network','') or 'Linea 1' in t.get('network',''):
        if t.get('name'): st.append([round(la,5),round(lo,5),t['name'],'Metro',1])
lines=[l for l in (m1,m2,mp) if l['g']]
acc={'det':float(open(W+'detour.txt').read())}; acc.update({k:v for k,v in ACC.items() if k.startswith('b_') or k.startswith('bt_')})
D=dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=[[k,en,col] for k,en,es,col in FAM],fames=[[k,es,col] for k,en,es,col in FAM],cong=cong,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=len(RES),k=K15,sens=sens,drop=drop),acc=acc)
json.dump(D,open(W+'D.json','w'),ensure_ascii=False,separators=(',',':'))
print('cong',len(cong),'areas',len(feats),'boro',len(boro),'st',len(st),[ (l['n'],len(l['g'])) for l in lines],'size',len(json.dumps(D,separators=(',',':'),ensure_ascii=False))//1024,'KB')
top=sorted([a for a in areas if a.get('gr')],key=lambda a:a['gr'][0])[:20]
for a in top: print(a['gr'],a['nn'],'|',a['b'],a['m']['pop'],round(a['m']['ppc'] or 0),round(a['m']['pov']),round(a['m']['chg']))
pickle.dump(areas,open(W+'areas_final.pkl','wb'))
