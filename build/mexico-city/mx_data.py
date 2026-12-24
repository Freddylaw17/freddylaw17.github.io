# Build D.json for the Mexico City map: AGEB areas with measures + Gap Index, alcaldías, churches, transport layers.
import pickle,json,math,collections,numpy as np,re,sys
sys.path.insert(0,'/tmp/mx/build')
from shapely.geometry import mapping
from shapely.ops import unary_union
from churches import FAM,LANGS,langs,norm,dist,denom
W='/tmp/mx/work/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
C=pickle.load(open(W+'cong.pkl','rb'))['cong'];
sys.path.insert(0,'/tmp/mx/build'); from accents import acc
for a in areas: a['n']=acc(a['n'])
for c in C:
    c['a']=acc(c['a']); c['rs']=acc(c['rs'])
    if c['ti']=='d': c['n']=acc(c['n'])
ACC=pickle.load(open(W+'access.pkl','rb'))
EV={}  # website / manual evidence: id -> (family, denomination, note)
try: EV=json.load(open('/tmp/mx/build/evidence.json'))
except Exception: pass
idx={a['id']:i for i,a in enumerate(areas)}
cnt=collections.Counter(c['area']['id'] for c in C)
def pc(a,b):
    return None if a is None or not b else 100*a/b
for i,a in enumerate(areas):
    c=a['c'];P=c.get('POBTOT') or 0;m={}
    m['pop']=P
    m['chg']=100*(P-a['p10'])/a['p10'] if a['p10'] and a['p10']>=500 else None
    m['u15']=pc(c.get('POB0_14'),P); m['o65']=pc(c.get('POB65_MAS'),P)
    m['cath']=pc(c.get('PCATOLICA'),P); m['evan']=pc(c.get('PRO_CRIEVA'),P); m['norel']=pc(c.get('PSIN_RELIG'),P); m['oth']=pc(c.get('POTRAS_REL'),P)
    m['nonc']=None if m['norel'] is None or m['oth'] is None else m['norel']+m['oth']
    m['mig']=pc(c.get('PNACOE'),P); m['ind']=pc(c.get('PHOG_IND'),P)
    m['esc']=c.get('GRAPROES') if not a['rural'] else None
    m['nohs']=pc(c.get('PSINDER'),P)
    m['noint']=None
    if c.get('VPH_INTER') is not None and c.get('TVIVPARHAB'): m['noint']=100-100*c['VPH_INTER']/c['TVIVPARHAB']
    for k in ('cath','evan','norel','oth','nonc','u15','o65','mig','ind','nohs','noint'):
        if m[k] is not None and P<50: m[k]=None
    m['ch']=round(10000*cnt[a['id']]/P,2) if P>=100 else None
    ppc,bey=ACC['main'].get(i,(None,None)); m['ppc']=ppc; m['beyond']=bey
    a['m']=m
RES=[i for i,a in enumerate(areas) if a['m']['pop']>=1000]
def fill(k):  # missing values in ranked areas: alcaldía residents-weighted mean (marked)
    s=collections.defaultdict(lambda:[0,0])
    for i in RES:
        v=areas[i]['m'][k]
        if v is not None: s[areas[i]['b']][0]+=v*areas[i]['m']['pop']; s[areas[i]['b']][1]+=areas[i]['m']['pop']
    nf=0
    for i in RES:
        if areas[i]['m'][k] is None: areas[i]['m'][k+'_f']=s[areas[i]['b']][0]/s[areas[i]['b']][1]; nf+=1
    return nf
print('filled nonc',fill('nonc'),'esc',fill('esc'),'nohs',fill('nohs'),'chg missing',sum(1 for i in RES if areas[i]['m']['chg'] is None))
def val(i,k):
    m=areas[i]['m']; return m[k] if m[k] is not None else m.get(k+'_f')
def prank(v):
    v=np.array(v,float); o=v.argsort(kind='mergesort'); r=np.empty(len(v)); r[o]=np.arange(len(v))
    for x in np.unique(v):
        k=np.where(v==x)[0]
        if len(k)>1: r[k]=r[k].mean()
    return 100*r/(len(v)-1)
def parts(acc='main',need='esc'):
    pn=prank([val(i,'nonc') for i in RES])
    pd=prank([-val(i,'esc') for i in RES]) if need=='esc' else prank([val(i,'nohs') for i in RES]) if need=='nohs' else (prank([-val(i,'esc') for i in RES])+prank([val(i,'nohs') for i in RES]))/2
    pp=prank([(ACC[acc][i][0] if ACC[acc].get(i) and ACC[acc][i][0] is not None else 1e9) for i in RES])
    pg=prank([(areas[i]['m']['chg'] if areas[i]['m']['chg'] is not None else 0) for i in RES])
    return np.vstack([pn,pd,pp,pg]).T
P=parts(); S=P.mean(1)
def ranks(s): o=(-s).argsort(kind='mergesort'); r=np.empty(len(s),int); r[o]=np.arange(1,len(s)+1); return r
rk=ranks(S)
rng=np.random.default_rng(20261223); Wt=rng.dirichlet([1,1,1,1],1000)
RK=np.array([ranks(P@w) for w in Wt]); lo=np.percentile(RK,5,axis=0).astype(int); hi=np.percentile(RK,95,axis=0).astype(int)
top5=len(RES)//5; robust=(RK<=top5).mean(0)>=.95
from scipy.stats import spearmanr
K15=max(1,round(len(RES)*.15))
def cmp(s2):
    r2=ranks(s2); return [round(float(spearmanr(S,s2)[0]),3),int(len(set(np.where(rk<=K15)[0])&set(np.where(r2<=K15)[0])))]
sens={'Walk limit 10 minutes (800 m)':cmp(parts('800').mean(1)),'Walk limit 20 minutes (1,600 m)':cmp(parts('1600').mean(1)),'Need = no health-service affiliation':cmp(parts(need='nohs').mean(1)),'Need = both measures':cmp(parts(need='both').mean(1))}
drop={'Without no religion and other faiths':cmp(P[:,[1,2,3]].mean(1)),'Without lower schooling':cmp(P[:,[0,2,3]].mean(1)),'Without residents per church':cmp(P[:,[0,1,3]].mean(1)),'Without growth':cmp(P[:,[0,1,2]].mean(1))}
print('ranked',len(RES),'K15',K15,sens,drop,'robust',int(robust.sum()))
for j,i in enumerate(RES):
    areas[i]['m']['gap']=round(float(S[j]),1); areas[i]['gr']=[int(rk[j]),int(lo[j]),int(hi[j]),[int(round(x)) for x in P[j]]]; areas[i]['cc']='l' if robust[j] else ''
def simp(g,t=0.00008):
    g=g.simplify(t,preserve_topology=True); js=mapping(g)
    def rnd(c):
        if isinstance(c[0],(float,int)): return [round(c[0],5),round(c[1],5)]
        return [rnd(x) for x in c]
    return dict(type=js['type'],coordinates=rnd(js['coordinates']))
KEYS=['pop','chg','u15','o65','cath','evan','norel','nonc','mig','ind','esc','nohs','noint','ch','ppc','beyond','gap']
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
DIO={'Azcapotzalco':'Diocese of Azcapotzalco','Iztapalapa':'Diocese of Iztapalapa','Xochimilco':'Diocese of Xochimilco','Tláhuac':'Diocese of Xochimilco','Milpa Alta':'Diocese of Xochimilco','Gustavo A. Madero':'Archdiocese of Mexico or Diocese of Azcapotzalco (the alcaldía is split)'}
TRAD={'C':'Catholic','O':'Orthodox and Eastern'}
def web(u):
    u=(u or '').strip().lower()
    if not u: return ''
    u=re.sub(r'^https?://','',u); dom=u.split('/')[0]
    if not re.fullmatch(r'[a-z0-9-]+(\.[a-z0-9-]+)+',dom) or dom.split('.')[-1] not in ('com','org','net','mx','church','info','site','app','tv','me','co','io','edu','ar'): return ''
    return 'https://'+u
cong=[];nev=0
for c in sorted(C,key=lambda c:norm(c['n'])):
    a=c['area']; g=c['g']; dn=c['dn']; dsrc=''
    if c['id'] in EV:
        e=EV[c['id']]; g=e[0] or g; dn=e[1] or dn; dsrc=e[2]; nev+=1
    if dn: dsrc=dsrc or ('r' if c['rs'] and denom(c['rs'])[1]==dn else 'n')
    if g=='C' and not dn:
        dn=DIO.get(a['b'],'Archdiocese of Mexico'); dsrc='t'
    if g=='C' and dn not in ('Archdiocese of Mexico','Diocese of Azcapotzalco','Diocese of Iztapalapa','Diocese of Xochimilco') and not dn.startswith('Archdiocese of Mexico or'):
        pass
    chap=1 if re.match(r'(CAPILLA|ERMITA|ORATORIO)\b',norm(c['n'])) else 0
    cong.append(dict(id=c['id'],n=c['n'],rs=c['rs'],g=g,fm=FN[g][0],ff=FN[g][1],dn=dn,ds=dsrc,a=c['a'],z=c['z'],b=a['b'],nt=a['n'],ni=a['id'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=web(c['w']),t=TRAD.get(g,'Protestant and evangelical'),tb='name',ti=c['ti'],lt=langs(c['n']+' '+c['rs']),ch=chap,y=c['year']))
print('evidence applied',nev)
# ---------- transport
O=pickle.load(open(W+'osm.pkl','rb'))
def inb(la,lo): return 19.04<=la<=19.6 and -99.4<=lo<=-98.9
wcol={};wname={};wmode={}
CB={'1':'#00a19a','2':'#8f4cb8','3':'#e5007d'}
for rid,(t,ws) in O['rel'].items():
    r=t.get('route');net=t.get('network','')
    if r=='subway': col=t.get('colour','#888');nm='Metro Línea '+t.get('ref','');md='METRO'
    elif r=='light_rail': col=t.get('colour','#0554ba');nm='Tren Ligero';md='LIGHT'
    elif r=='train' and 'Suburbano' in net: col='#BF1600';nm='Tren Suburbano';md='TRAIN'
    elif r=='train' and 'Insurgente' in t.get('name',''): col='#6d6e71';nm='Tren Interurbano El Insurgente';md='TRAIN'
    elif r=='aerialway' and 'Cablebús' in net: col=CB.get(t.get('ref',''),'#00a19a');nm='Cablebús Línea '+t.get('ref','');md='CABLE'
    else: continue
    for w in ws: wcol[w]=col;wname[w]=nm;wmode[w]=md
lines=collections.OrderedDict()
for wid,cs,t in O['lines']:
    if t.get('highway')=='busway': k=('Metrobús','#c1121f','BRT')
    elif wid in wcol: k=(wname[wid],wcol[wid],wmode[wid])
    else: continue
    seg=[[lo,la] for la,lo in cs]
    if not any(inb(la,lo) for lo,la in seg): continue
    lines.setdefault(k,{'n':k[0],'c':k[1],'m':k[2],'g':[]})['g'].append(seg)
order={'METRO':0,'LIGHT':1,'TRAIN':2,'CABLE':3,'BRT':4}
lines=sorted(lines.values(),key=lambda l:(order[l['m']],l['n']))
st=collections.OrderedDict()
for la,lo,t in O['st']:
    if not inb(la,lo): continue
    n=t.get('name');
    if not n: continue
    net=t.get('network','')+' '+t.get('station','')+' '+t.get('railway','')
    mode='Metro' if 'subway' in net or 'Metro' in net else 'Tren Ligero' if 'light_rail' in net or 'Ligero' in net else 'Cablebús' if 'Cable' in net else 'Mexicable' if 'Mexicable' in net else 'Tren'
    key=(n,mode); e=st.setdefault(key,[la,lo,n,mode,1 if mode in('Metro','Tren Ligero') else 0])
st=[[round(e[0],5),round(e[1],5),e[2],e[3],e[4]] for e in st.values()]
D=dict(nta=dict(type='FeatureCollection',features=feats),boro=boro,fam=[[k,en,col] for k,en,es,col in FAM],fames=[[k,es,col] for k,en,es,col in FAM],cong=cong,lay=dict(lines=lines,st=st,hs=[],sch=[]),gap=dict(n=len(RES),k=K15,sens=sens,drop=drop))
json.dump(D,open(W+'D.json','w'),ensure_ascii=False,separators=(',',':'))
print('cong',len(cong),'nta',len(feats),'boro',len(boro),'lines',[(l['n'],len(l['g'])) for l in lines][:30],'st',len(st),'size',len(json.dumps(D,separators=(',',':'),ensure_ascii=False))//1024,'KB')
top=sorted([a for a in areas if a.get('gr')],key=lambda a:a['gr'][0])[:20]
for a in top: print(a['gr'],a['n'],'|',a['b'],a['m']['pop'],round(a['m']['ppc'] or 0),round(a['m']['nonc'] or -1,1),a['m']['esc'],a['m']['chg'] and round(a['m']['chg']))
pickle.dump(areas,open(W+'areas_final.pkl','wb'))
