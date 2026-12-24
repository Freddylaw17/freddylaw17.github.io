# Build D.json for the Caracas map: 400 m hexagon pieces with measures + Gap Index (access only), 32 parishes,
# churches, transport.
import pickle,json,collections,numpy as np,re,sys,html,glob
sys.path.insert(0,'/tmp/ca/build')
from shapely.geometry import mapping
from churches import FAM,norm,dist
W='/tmp/ca/work/';R='/tmp/ca/raw/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']; DS=A['dist']
C=pickle.load(open(W+'cong.pkl','rb')); ACC=pickle.load(open(W+'access.pkl','rb'))
# municipality Census 2011 age (citypopulation.de pages of INE census tables)
MA={}
for f in glob.glob(R+'cpm/*.html'):
    s=open(f,encoding='utf8').read(); t={}
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>',s,re.S):
        cells=[html.unescape(re.sub('<[^>]+>','',c)).strip() for c in re.findall(r'<td[^>]*>(.*?)</td>',row,re.S)]
        if len(cells)==2: t[cells[0]]=int(cells[1].replace(',',''))
    mun={'0101':'Libertador','1503':'Baruta','1507':'Chacao','1509':'El Hatillo','1519':'Sucre'}[f.split('/')[-1][:4]]
    tot=t['0-14 years']+t['15-64 years']+t['65+ years']
    MA[mun]=dict(u15=100*t['0-14 years']/tot,o65=100*t['65+ years']/tot)
for d in DS:
    d['m']=dict(u15=MA[d['mun']]['u15'],o65=MA[d['mun']]['o65'],c11=d['c11'])
for a in areas:
    if a['nd']>1200: a['n']=a['b']+', outer area'
dup=collections.Counter((a['u'],a['n']) for a in areas); k2=collections.Counter()
for a in sorted(areas,key=lambda a:-a['pop']):
    key=(a['u'],a['n'])
    if dup[key]>1: k2[key]+=1; a['nn']=a['n']+' ('+str(k2[key])+')'
    else: a['nn']=a['n']
for c in C:
    if c['ai'] is None:
        c['ai']=min((i for i,a in enumerate(areas) if a['b']==c['dist']),key=lambda i:dist(areas[i]['la'],areas[i]['lo'],c['la'],c['lo']))
cnt=collections.Counter(c['ai'] for c in C)
DD={d['u']:d for d in DS}
for i,a in enumerate(areas):
    P=a['pop']; dm=DD[a['u']]['m']; m={}
    m['pop']=P; m['dens']=P/(a['geom'].area*109500*110600/10000) if P else 0
    for k in ('u15','o65'): m[k]=dm[k]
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
def parts(acc='main'):
    pp=prank([(ACC[acc][i][0] if ACC[acc].get(i) and ACC[acc][i][0] is not None else 1e9+areas[i]['m']['pop']) for i in RES])
    pb=prank([(ACC[acc][i][1] if ACC[acc].get(i) else 100)*areas[i]['m']['pop']/100 for i in RES])
    return np.vstack([pp,pb]).T
P=parts(); S=P.mean(1)
def ranks(s): o=(-s).argsort(kind='mergesort'); r=np.empty(len(s),int); r[o]=np.arange(1,len(s)+1); return r
rk=ranks(S)
rng=np.random.default_rng(20261223); Wt=rng.dirichlet([1,1],1000)
RK=np.array([ranks(P@w) for w in Wt]); lo=np.percentile(RK,5,axis=0).astype(int); hi=np.percentile(RK,95,axis=0).astype(int)
top5=len(RES)//5; robust=(RK<=top5).mean(0)>=.95
from scipy.stats import spearmanr
K15=max(1,round(len(RES)*.15))
def cmp(s2):
    r2=ranks(s2); return [round(float(spearmanr(S,s2)[0]),3),int(len(set(np.where(rk<=K15)[0])&set(np.where(r2<=K15)[0])))]
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1))}
drop={'Residents per church only':cmp(P[:,0]),'Residents beyond a 15-minute walk only':cmp(P[:,1])}
print('ranked',len(RES),'K15',K15,sens,drop,'robust',int(robust.sum()))
for j,i in enumerate(RES):
    areas[i]['m']['gap']=round(float(S[j]),1); areas[i]['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in P[j]]]; areas[i]['cc']='l' if robust[j] else ''
def simp(g,t=0.00004):
    g=g.simplify(t,preserve_topology=True); js=mapping(g)
    def rnd(c):
        if isinstance(c[0],(float,int)): return [round(c[0],5),round(c[1],5)]
        return [rnd(x) for x in c]
    return dict(type=js['type'],coordinates=rnd(js['coordinates']))
KEYS=['pop','dens','u15','o65','ch','ppc','beyond','gap']
feats=[]
for i,a in enumerate(areas):
    m=a['m']; mm={k:[None if m.get(k) is None else round(float(m[k]),2),None,1] for k in KEYS}
    p=dict(id=a['id'],n=a['nn'],b=a['b'],r=a['mun'],res=m['pop']>=100,m=mm,cc=a.get('cc',''),ru=0)
    if a.get('gr'): p['gr']=a['gr']
    feats.append(dict(type='Feature',properties=p,geometry=simp(a['geom'])))
boro=[]
for d in sorted(DS,key=lambda d:norm(d['n'])):
    c=d['g'].representative_point()
    boro.append(dict(type='Feature',properties=dict(n=d['n'],c=[round(c.y,4),round(c.x,4)],u=d['u'],prov=d['mun'],m={k:round(v,2) for k,v in d['m'].items()},p26=d['pop'],c11=d['c11']),geometry=simp(d['g'],0.0002)))
FN={k:(en,es,col) for k,en,es,col in FAM}
TRAD={'C':'Catholic','O':'Orthodox and Eastern'}
def web(u):
    u=(u or '').strip().lower()
    if not u: return ''
    u=re.sub(r'^https?://','',u).rstrip('/'); dom=u.split('/')[0]
    if not re.fullmatch(r'[a-z0-9-]+(\.[a-z0-9-]+)+',dom) or dom.split('.')[-1] not in ('com','org','net','ve','church','info','site','app','tv','me','io','edu') or dom in('gmail.com','tuiter.com','n9.cl'): return ''
    return 'https://'+u
cong=[]
for k,c in enumerate(sorted(C,key=lambda c:norm(c['n']))):
    a=areas[c['ai']]
    cong.append(dict(id='K%04d'%(k+1),n=re.sub(r'^\d+\.\s+','',c['n']),rs='',g=c['g'],fm=FN[c['g']][0],ff=FN[c['g']][1],dn=c['dn'],ds=c['ds'],a=c['a'],z='',b=c['dist'],nt=a['nn'],ni=a['id'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=web(c['w']),t=TRAD.get(c['g'],'Protestant and evangelical'),tb='name',ti=c['ti'],sr=c['srcs'],lt=c['lt'],ch=c['ch'],y=''))
# transport (OpenStreetMap): Metro lines by route relation, cable cars, the Caracas–Cúa railway, BusCaracas
O=pickle.load(open(W+'osm.pkl','rb'))
wref={}
for rid,(t,ws) in O['rel'].items():
    r=t.get('ref',''); rt=t.get('route')
    key=None
    if rt=='subway' and r in('L1','L2','L3','L4'): key=r
    elif rt=='subway' and r=='T1': key='LT'
    elif rt=='light_rail' and r=='CAT': key='CAB'
    elif rt=='aerialway' and r=='CAB': key='CAB'
    elif rt=='train': key='TR'
    if key:
        for w in ws: wref.setdefault(w,key)
LN={'L1':('Metro Line 1','#e3001b','METRO'),'L2':('Metro Line 2','#00a650','METRO'),'L3':('Metro Line 3','#0072bc','METRO'),'L4':('Metro Line 4','#f4c400','METRO'),
    'CAB':('Metrocable and Cabletrén','#4b4b4b','CABLE'),'LT':('Los Teques Metro','#6a3d9a','METRO'),'TR':('Ezequiel Zamora railway (to Cúa)','#2e7d32','RAIL'),'BUS':('BusCaracas (busway)','#c1121f','BRT')}
G={k:{'n':v[0],'c':v[1],'m':v[2],'g':[]} for k,v in LN.items()}
for wid,cs,t in O['lines']:
    seg=[[lo,la] for la,lo in cs]; k=wref.get(wid)
    if not k:
        nm=t.get('name','')
        if t.get('highway')=='busway': k='BUS'
        elif 'Ferrocarril' in nm: k='TR'
        elif 'Los Teques' in nm: k='LT'
        elif t.get('aerialway') or 'Cabletr' in nm: k='CAB' if 'Teleférico' not in nm else None
        else:
            m=re.search(r'Línea (\d) del Metro de Caracas',nm); k='L'+m.group(1) if m else None
    if k: G[k]['g'].append(seg)
lines=[G[k] for k in ['L1','L2','L3','L4','CAB','LT','TR','BUS'] if G[k]['g']]
from shapely.geometry import Point
from shapely.ops import unary_union
CITY=unary_union([d['g'] for d in DS])
st=[]
for la,lo,t in O['st']:
    if not t.get('name') or not CITY.contains(Point(lo,la)): continue
    if t.get('network','')=='Metro de Caracas' or t.get('station')=='subway': st.append([round(la,5),round(lo,5),t['name'],'Metro',0])
acc={'det':float(open(W+'detour.txt').read())}; acc.update({k:v for k,v in ACC.items() if k.startswith('b_') or k.startswith('bt_')})
D=dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=[[k,en,col] for k,en,es,col in FAM],fames=[[k,es,col] for k,en,es,col in FAM],cong=cong,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=len(RES),k=K15,sens=sens,drop=drop),acc=acc,
       meta=dict(K=round(A['K'],4),KT=A['KT'],CT=A['CT']))
json.dump(D,open(W+'D.json','w'),ensure_ascii=False,separators=(',',':'))
print('cong',len(cong),'areas',len(feats),'boro',len(boro),'st',len(st),[(l['n'],len(l['g'])) for l in lines],'size',len(json.dumps(D,separators=(',',':'),ensure_ascii=False))//1024,'KB')
top=sorted([a for a in areas if a.get('gr')],key=lambda a:a['gr'][0])[:20]
for a in top: print(a['gr'],a['nn'],'|',a['b'],a['m']['pop'],round(a['m']['ppc'] or 0),round(a['m']['beyond']))
rob=collections.Counter(a['b'] for a in areas if a.get('cc')=='l'); print('robust by parish',rob.most_common())
pickle.dump(areas,open(W+'areas_final.pkl','wb'))
