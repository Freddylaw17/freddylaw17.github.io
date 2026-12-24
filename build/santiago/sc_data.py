# Build D.json for the Gran Santiago map: census zones with measures + Gap Index, comunas, churches, transport layers.
import pickle,json,math,collections,numpy as np,re,sys
sys.path.insert(0,'/tmp/sc/build')
from shapely.geometry import mapping,shape,Point,LineString
from shapely.ops import unary_union
from churches import FAM,norm,dist
W='/tmp/sc/work/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
C=pickle.load(open(W+'cong.pkl','rb')); ACC=pickle.load(open(W+'access.pkl','rb'))
cnt=collections.Counter(c['ai'] for c in C)
def pc(a,b): return None if a is None or not b else 100*a/b
for i,a in enumerate(areas):
    c=a['c'];P=c['n_per'] or 0;m={}
    m['pop']=P
    m['dens']=P/(a['geom'].area*110900*92700/10000) if P else 0
    u18=(c['n_edad_0_5'] or 0)+(c['n_edad_6_13'] or 0)+(c['n_edad_14_17'] or 0)
    m['u18']=pc(u18,P); m['o60']=pc(c['n_edad_60_mas'],P)
    m['imm']=pc(c['n_inmigrantes'],P)
    p15=P-(c['n_edad_0_5'] or 0)-(c['n_edad_6_13'] or 0)-0.25*(c['n_edad_14_17'] or 0)
    m['norel']=max(0,100-pc(c['n_religion'],p15)) if p15>0 and c['n_religion'] is not None else None
    m['yrs']=c['prom_escolaridad18']
    ed=sum((c[k] or 0) for k in ('n_cine_nunca_curso_primera_infancia','n_cine_primaria','n_cine_secundaria','n_cine_terciaria_maestria_doctorado','n_cine_especial_diferencial'))
    m['lowed']=pc((c['n_cine_nunca_curso_primera_infancia'] or 0)+(c['n_cine_primaria'] or 0),ed); m['univ']=pc(c['n_cine_terciaria_maestria_doctorado'],ed)
    vo=c['n_vp_ocupada'] or 0
    m['crowd']=pc(c['n_viv_hacinadas'],vo); m['noint']=100-pc(c['n_internet'],vo) if vo else None; m['apt']=pc(c['n_tipo_viv_depto'],c['n_vp'] or 0)
    for k in ('u18','o60','imm','norel','yrs','lowed','univ','crowd','noint','apt'):
        if m[k] is not None and P<50: m[k]=None
    m['ch']=round(10000*cnt[i]/P,2) if P>=100 else None
    ppc,bey=ACC['main'].get(i,(None,None)); m['ppc']=ppc; m['beyond']=bey
    a['m']=m
RES=[i for i,a in enumerate(areas) if a['m']['pop']>=1000]
print('ranked',len(RES),'missing yrs',sum(1 for i in RES if areas[i]['m']['yrs'] is None),'missing norel',sum(1 for i in RES if areas[i]['m']['norel'] is None))
def val(i,k):
    v=areas[i]['m'][k]; return v if v is not None else np.nan
def prank(v):
    v=np.array(v,float); v=np.where(np.isnan(v),np.nanmedian(v),v); o=v.argsort(kind='mergesort'); r=np.empty(len(v)); r[o]=np.arange(len(v))
    for x in np.unique(v):
        k=np.where(v==x)[0]
        if len(k)>1: r[k]=r[k].mean()
    return 100*r/(len(v)-1)
def parts(acc='main',need='yrs'):
    pn={'yrs':prank([-val(i,'yrs') for i in RES]),'crowd':prank([val(i,'crowd') for i in RES])}
    pd=pn[need] if need in pn else (pn['yrs']+pn['crowd'])/2
    pr=prank([val(i,'norel') for i in RES])
    pp=prank([(ACC[acc][i][0] if ACC[acc].get(i) and ACC[acc][i][0] is not None else 1e9) for i in RES])
    return np.vstack([pd,pr,pp]).T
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
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1)),'Need = overcrowded homes':cmp(parts(need='crowd').mean(1)),'Need = both measures':cmp(parts(need='both').mean(1))}
drop={'Without schooling':cmp(P[:,[1,2]].mean(1)),'Without no religion':cmp(P[:,[0,2]].mean(1)),'Without residents per church':cmp(P[:,[0,1]].mean(1))}
print('K15',K15,sens,drop,'robust',int(robust.sum()))
for j,i in enumerate(RES):
    areas[i]['m']['gap']=round(float(S[j]),1); areas[i]['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in P[j]]]; areas[i]['cc']='l' if robust[j] else ''
def simp(g,t=0.00006):
    g=g.simplify(t,preserve_topology=True); js=mapping(g)
    def rnd(c):
        if isinstance(c[0],(float,int)): return [round(c[0],5),round(c[1],5)]
        return [rnd(x) for x in c]
    return dict(type=js['type'],coordinates=rnd(js['coordinates']))
KEYS=['pop','dens','u18','o60','imm','norel','yrs','lowed','univ','crowd','noint','apt','ch','ppc','beyond','gap']
feats=[]
for i,a in enumerate(areas):
    m=a['m']; mm={k:[None if m.get(k) is None else round(float(m[k]),2),None,1] for k in KEYS}
    p=dict(id=a['id'],n=a['n'],b=a['com'],r=a['com'],res=m['pop']>=100,m=mm,cc=a.get('cc',''),ru=0,zc=a['code'],ds=a['dist'])
    if a.get('gr'): p['gr']=a['gr']
    feats.append(dict(type='Feature',properties=p,geometry=simp(a['geom'])))
byc=collections.defaultdict(list)
for a in areas: byc[a['com']].append(a['geom'])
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
    if not re.fullmatch(r'[a-z0-9-]+(\.[a-z0-9-]+)+',dom) or dom.split('.')[-1] not in ('com','org','net','cl','church','info','site','app','tv','me','io','edu','ar','es','us'): return ''
    return 'https://'+u
cong=[]
for k,c in enumerate(sorted(C,key=lambda c:norm(c['n']))):
    a=areas[c['ai']]
    t='Catholic' if c['g']=='C' else 'Orthodox and Eastern' if c['g']=='O' else 'Protestant and evangelical'
    if c['g']=='O' and re.search('Maronite|Melkite|Ukrainian',c['dn'] or ''): t='Catholic'
    cong.append(dict(id='S%04d'%(k+1),n=c['n'],rs='',g=c['g'],fm=FN[c['g']][0],ff=FN[c['g']][1],dn=c['dn'],ds=c['ds'],a=c['a'],z='',b=a['com'],nt=a['n'],ni=a['id'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=web(c['w']),t=t,tb='name',ti=c['ti'],sr=c['srcs'],lt=c['lt'],ch=c['ch'],y=''))
# ---------- transport
O=pickle.load(open(W+'osm.pkl','rb')); L7=pickle.load(open(W+'l7.pkl','rb'))
wg={wid:cs for wid,cs,t in O['lines']}
lines=[]
for ref,nm,col in [('L1','Line 1','#cc0000'),('L2','Line 2','#ffbe2e'),('L3','Line 3','#83441d'),('L4','Line 4','#292d91'),('L4A','Line 4A','#0099ff'),('L5','Line 5','#006633'),('L6','Line 6','#8e16a1')]:
    segs=[];seen=set()
    for rid,(t,ws) in O['rel'].items():
        if t.get('route')=='subway' and t.get('ref')==ref and t.get('name','').startswith('Línea'):
            for w in ws:
                if w in wg and w not in seen: seen.add(w); segs.append([[lo,la] for la,lo in LineString([(b,a) for a,b in wg[w]]).simplify(0.00003).coords[:]] if False else [[round(lo,5),round(la,5)] for la,lo in wg[w]])
    lines.append({'n':'Metro '+nm,'c':col,'m':ref,'g':segs})
l7={'n':'Metro Line 7 (under construction)','c':'#868383','m':'L7','g':[[[round(lo,5),round(la,5)] for la,lo in cs] for wid,cs,t in L7['lines'] if t.get('name')=='Línea 7']}
print('lines',[(l['n'],len(l['g'])) for l in lines+[l7]])
st=[]
for la,lo,t in O['st']:
    nm=t.get('name')
    if not nm: continue
    if t.get('station')=='subway' or t.get('network')=='Metro de Santiago': st.append([round(la,5),round(lo,5),nm,'Metro',1])
    elif t.get('network')=='Alameda - Nos': st.append([round(la,5),round(lo,5),nm,'Tren Nos',0])
D=dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=[[k,en,col] for k,en,es,col in FAM],fames=[[k,es,col] for k,en,es,col in FAM],cong=cong,lay=dict(lines=lines+[l7],st=st,hs=[],sch=[]),gap=dict(n=len(RES),k=K15,sens=sens,drop=drop),acc=dict(det=float(open(W+'detour.txt').read()),**{k:v for k,v in ACC.items() if k.startswith('b_') or k.startswith('tot_')}))
json.dump(D,open(W+'D.json','w'),ensure_ascii=False,separators=(',',':'))
print('cong',len(cong),'areas',len(feats),'boro',len(boro),'st',len(st),'size',len(json.dumps(D,separators=(',',':'),ensure_ascii=False))//1024,'KB')
top=sorted([a for a in areas if a.get('gr')],key=lambda a:a['gr'][0])[:15]
for a in top: print(a['gr'],a['n'],'|',a['com'],a['m']['pop'],round(a['m']['ppc'] or 0),a['m']['yrs'],a['m']['norel'] and round(a['m']['norel']))
pickle.dump(areas,open(W+'areas_final.pkl','wb'))
