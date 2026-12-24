import pickle,json,math,collections,numpy as np,re
from shapely.geometry import mapping,shape,box
from shapely.ops import unary_union
from churches import FAM,LANGS,langs,norm,dist
W='/tmp/pa/';R='/tmp/pa/raw/'
areas=pickle.load(open(W+'areas.pkl','rb')); CC=pickle.load(open(W+'cong.pkl','rb')); C=CC['cong']; ACC=pickle.load(open(W+'access.pkl','rb'))
idx={a['id']:i for i,a in enumerate(areas)}
# churches per IRIS
cnt=collections.Counter(c['area']['id'] for c in C)
# poverty: fill missing with residents-weighted commune mean (stated in method)
cm=collections.defaultdict(lambda:[0,0])
for a in areas:
    if a['m']['pov'] is not None and a['m']['pop']>0: cm[a['com']][0]+=a['m']['pov']*a['m']['pop']; cm[a['com']][1]+=a['m']['pop']
for i,a in enumerate(areas):
    m=a['m']; m['povf']=0
    if m['pov'] is None and cm[a['com']][1]>0: m['pov_i']=cm[a['com']][0]/cm[a['com']][1]; m['povf']=1
    else: m['pov_i']=m['pov']
    m['ch']=round(10000*cnt[a['id']]/m['pop'],2) if m['pop']>=100 else None
    ppc,bey=ACC['main'].get(i,(None,None)); m['ppc']=ppc; m['beyond']=bey
RES=[i for i,a in enumerate(areas) if a['m']['pop']>=1000]
def prank(v):  # percentile rank 0-100 (ties averaged); None -> handled by caller
    v=np.array(v,float); o=v.argsort(kind='mergesort'); r=np.empty(len(v)); r[o]=np.arange(len(v))
    # average ties
    for val in np.unique(v):
        k=np.where(v==val)[0]
        if len(k)>1: r[k]=r[k].mean()
    return 100*r/(len(v)-1)
def parts(acc='main',need='pov',growth=True):
    need_v=[ (areas[i]['m']['pov_i'] if need=='pov' else areas[i]['m']['hlm'] or 0) if need!='both' else None for i in RES]
    if need=='both':
        a=prank([areas[i]['m']['pov_i'] for i in RES]); b=prank([areas[i]['m']['hlm'] or 0 for i in RES]); pn=(a+b)/2
    else: pn=prank(need_v)
    pp=prank([ (ACC[acc][i][0] if ACC[acc][i][0] is not None else 1e9) for i in RES])
    pg=prank([ (areas[i]['m']['chg'] if areas[i]['m']['chg'] is not None else 0) for i in RES])
    return np.vstack([pn,pp,pg]).T
P=parts(); S=P.mean(1)
def ranks(s): o=(-s).argsort(kind='mergesort'); r=np.empty(len(s),int); r[o]=np.arange(1,len(s)+1); return r
rk=ranks(S)
rng=np.random.default_rng(20261222); Wt=rng.dirichlet([1,1,1],1000)
RK=np.array([ranks(P@w) for w in Wt])
lo=np.percentile(RK,5,axis=0).astype(int); hi=np.percentile(RK,95,axis=0).astype(int)
top5=len(RES)//5; robust=(RK<=top5).mean(0)>=.95
from scipy.stats import spearmanr
def cmp(s2):
    r2=ranks(s2); k=max(1,round(len(RES)*.15))
    return [round(spearmanr(S,s2)[0],3), int(len(set(np.where(rk<=k)[0])&set(np.where(r2<=k)[0])))]
K15=max(1,round(len(RES)*.15))
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1)),'Need = social housing (HLM) share':cmp(parts(need='hlm').mean(1)),'Need = both measures':cmp(parts(need='both').mean(1))}
drop={'Without need':cmp(P[:,[1,2]].mean(1)),'Without residents per church':cmp(P[:,[0,2]].mean(1)),'Without growth':cmp(P[:,[0,1]].mean(1))}
print('ranked',len(RES),'top15%',K15,sens,drop,'robust',robust.sum())
for j,i in enumerate(RES):
    m=areas[i]['m']; m['gap']=round(float(S[j]),1); areas[i]['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in P[j]]]; areas[i]['cc']='l' if robust[j] else ''
# ---------- geometry (simplified)
def simp(g,t=0.00006):
    g=g.simplify(t,preserve_topology=True)
    js=mapping(g)
    def rnd(c):
        if isinstance(c[0],(float,int)): return [round(c[0],5),round(c[1],5)]
        return [rnd(x) for x in c]
    js=dict(type=js['type'],coordinates=rnd(js['coordinates']))
    return js
KEYS=['pop','chg','u15','o65','imm','etr','hlm','own','pov','med','ch','ppc','beyond','gap']
feats=[]
for i,a in enumerate(areas):
    m=a['m']; mm={}
    for k in KEYS:
        v=m.get(k)
        mm[k]=[None if v is None else round(float(v),2),None,1]
    if m.get('povf'): mm['pov']=[round(m['pov_i'],2),None,1,'c']
    p=dict(id=a['id'],n=a['n'],b=a['b'],r=a['dep'],res=m['pop']>=100,m=mm,cc=a.get('cc',''))
    if a.get('gr'): p['gr']=a['gr']
    feats.append(dict(type='Feature',properties=p,geometry=simp(a['geom'])))
# communes (+ Paris arrondissements)
byc=collections.defaultdict(list)
for a in areas: byc[a['b']].append(a['geom'])
boro=[]
for n,gs in sorted(byc.items()):
    u=unary_union(gs).buffer(0); c=u.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=n,c=[round(c.y,4),round(c.x,4)]),geometry=simp(u,0.0001)))
# ---------- churches
FN={k:(en,fr,col) for k,en,fr,col in FAM}
TRAD={'C':'Catholic','O':'Orthodox and Eastern'}
cong=[]
for k,c in enumerate(sorted(C,key=lambda c:norm(c['n']))):
    a=c['area']
    cong.append(dict(id=('O'+c['osm']) if c['osm'] else 'S'+re.sub(r'\D','',c['dn'])[:9]+'-'+a['id'][-4:],n=c['n'],g=c['g'],fm=FN[c['g']][0],ff=FN[c['g']][1],dn=c['dn'],a=c['a'],z=c['z'],b=a['b'],nt=a['n'],ni=a['id'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=c['w'],t=TRAD.get(c['g'],'Protestant and other'),tb='name',ti=c['ti'],ev='',lt=langs(c['n']+' '+c['dn']),ch=1 if c['chap'] else 0))
ids=collections.Counter(x['id'] for x in cong)
for x in cong:
    if ids[x['id']]>1: x['id']+=('-'+str(abs(hash(x['n']))%997))
assert len({x['id'] for x in cong})==len(cong)
# ---------- layers
def inb(la,lo): return 48.66<=la<=49.04 and 2.12<=lo<=2.64
tr=json.load(open(R+'traces-du-reseau-ferre-idf.geojson'))['features']
lines=collections.OrderedDict()
for f in tr:
    p=f['properties']
    if p['mode'] not in('METRO','RER','TRAMWAY','TRAIN','VAL','CABLE'): continue
    g=f['geometry']; segs=[g['coordinates']] if g['type']=='LineString' else g['coordinates']
    for s in segs:
        s=[[round(x,5),round(y,5)] for x,y in s]
        if not any(inb(y,x) for x,y in s): continue
        k=p['res_com']; lines.setdefault(k,{'n':k,'c':'#'+(p.get('colourweb_hexa') or '888888'),'m':p['mode'],'g':[]})['g'].append(s)
order={'METRO':0,'RER':1,'TRAIN':2,'TRAMWAY':3,'VAL':4,'CABLE':5}
lines=sorted(lines.values(),key=lambda l:(order[l['m']],l['n']))
gs=json.load(open(R+'emplacement-des-gares-idf.geojson'))['features']
st=collections.OrderedDict()
MODE={'METRO':'Métro','RER':'RER','TRAIN':'Train','TRAMWAY':'Tram','VAL':'Orlyval','CABLE':'Câble'}
for f in gs:
    p=f['properties']; la,lo=p['geo_point_2d']['lat'],p['geo_point_2d']['lon']
    if not inb(la,lo): continue
    k=p['nom_zdc'] or p['nom_gares']
    e=st.setdefault(k,[la,lo,k,set(),0])
    e[3].add(MODE.get(p['mode'],p['mode'])+' '+(p.get('indice_lig') or '')); 
    if p['mode'] in('METRO','RER'): e[4]=1
st=[[round(e[0],5),round(e[1],5),e[2],' · '.join(sorted(e[3])),e[4]] for e in st.values()]
pj=json.load(open(R+'gares-stations-et-poles-dechanges-multimodaux-en-projet-en-ile-de-france.geojson'))['features']
cxy=[(c['la'],c['lo']) for c in cong]
hs=[];seen=set()
for f in pj:
    p=f['properties']
    if p['statut']!='Travaux' or p['mode'] not in('métro','tram','train'): continue
    la,lo=p['geo_point_2d']['lat'],p['geo_point_2d']['lon']
    if not inb(la,lo): continue
    n=p['nom_arret'] or p['operation']; key=(n,p['res_com'])
    if key in seen: continue
    seen.add(key)
    near=sum(1 for a,b in cxy if dist(la,lo,a,b)<=500)
    hs.append([round(la,5),round(lo,5),n,p['res_com'].title().replace('Metro','Métro'),0,'',0,near])
D=dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=[[k,en,col] for k,en,fr,col in FAM],famfr=[[k,fr,col] for k,en,fr,col in FAM],cong=cong,lay=dict(lines=lines,st=st,hs=hs,sch=[]),gap=dict(n=len(RES),k=K15,sens=sens,drop=drop))
json.dump(D,open(W+'D.json','w'),ensure_ascii=False,separators=(',',':'))
print('cong',len(cong),'nta',len(feats),'boro',len(boro),'lines',len(lines),'st',len(st),'hs',len(hs),'size',len(json.dumps(D,separators=(',',':'),ensure_ascii=False))//1024,'KB')
top=sorted([a for a in areas if a.get('gr')],key=lambda a:a['gr'][0])[:15]
for a in top: print(a['gr'],a['n'],a['b'],a['m']['pop'],round(a['m']['ppc'] or 0),a['m']['pov_i'],a['m']['chg'])
