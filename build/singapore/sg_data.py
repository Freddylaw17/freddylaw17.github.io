# assemble the D object for singapore/index.html + CSV/GeoJSON downloads
import json,csv,re,math,collections,random
import numpy as np
from shapely.geometry import shape,mapping,Point
from shapely.strtree import STRtree
W='/tmp/sg/'
CH=json.load(open(W+'churches_final.json')); cong=CH['cong']
A={a['id']:collections.defaultdict(lambda:None,a) for a in json.load(open(W+'areas.json'))}
AC={k:json.load(open(W+f)) for k,f in (('1200','access.json'),('800','access_800.json'),('1600','access_1600.json'))}
szf=json.load(open(W+'raw/sz_bnd.geojson'))['features']
paf=json.load(open(W+'raw/pa_bnd.geojson'))['features']
def T(s): 
    s=s.title().replace("'S","'s")
    return re.sub(r'\b(Of|And|The)\b',lambda m:m.group(1).lower(),s).replace('Mrt','MRT').replace(' Ii',' II')
# ---------- church counts per subzone
cnt=collections.Counter(c['szid'] for c in cong if c['la'] is not None and c['szid'])
# HDB blocks under construction
uc=json.load(open(W+'raw/hdb_uc.geojson'))['features']
polys=[shape(f['geometry']) for f in szf]; ids=[f['properties']['SUBZONE_C'] for f in szf]; tree=STRtree(polys)
def which(x,y):
    p=Point(x,y)
    for i in tree.query(p):
        if polys[i].contains(p): return ids[i]
ucpts=[]
for f in uc:
    g=shape(f['geometry']);c=g.representative_point();s=which(c.x,c.y)
    ucpts.append((c.y,c.x,f['properties']['BLK_NO'],f['properties']['POSTAL_COD'],g.area*1.2e10,s))
ucn=collections.Counter(p[5] for p in ucpts)
# ---------- measures
def r1(v): return None if v is None else round(float(v),2)
rows={}
for sid,a in A.items():
    a=collections.defaultdict(lambda:None,a)
    pop=a['pop'] or 0; ok=pop>=1000
    ac=AC['1200'].get(sid,{})
    m=dict(pop=[pop,None,pop>0],u15=[r1(a['u15']),None,ok],o65=[r1(a['o65']),None,ok],chi=[r1(a['chi']),None,ok],mal=[r1(a['mal']),None,ok],ind=[r1(a['ind']),None,ok],oth=[r1(a['oth']),None,ok],
      chr=[r1(a['chr_e']),None,ok],cath=[r1(a['cath_e']),None,ok],norel=[r1(a['norel_e']),None,ok],chrpa=[r1(a['chr_pa']),None,a['chr_pa'] is not None],
      bud=[r1(a['bud_e']),None,ok],isl=[r1(a['isl_e']),None,ok],hin=[r1(a['hin_e']),None,ok],
      hdb12=[r1(a['hdb12']),None,ok],inc=[r1(a['inc']),None,a['inc'] is not None],noemp=[r1(a['noemp']),None,a['noemp'] is not None],uni=[r1(a['uni']),None,a['uni'] is not None],
      en=[r1(a['l_en']),None,a['l_en'] is not None],zh=[r1(a['l_zh']),None,a['l_zh'] is not None],dia=[r1(a['l_dia']),None,a['l_dia'] is not None],ms=[r1(a['l_ms']),None,a['l_ms'] is not None],ta=[r1(a['l_ta']),None,a['l_ta'] is not None],
      hdb=[r1(a['hdb']),None,ok],condo=[r1(a['condo']),None,ok],landed=[r1(a['landed']),None,ok],chg=[r1(a['chg']),None,ok and (a['pop20'] or 0)>=1000],
      uc=[r1(1000*ucn.get(sid,0)/pop) if pop else None,None,ok],
      ch=[r1(1e4*cnt.get(sid,0)/pop) if pop else None,None,ok],
      ppc=[r1(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[r1(ac.get('beyond')),None,ok and ac.get('beyond') is not None])
    rows[sid]=m
# ---------- Church Presence Gap Index (London method: 4 parts, percentile ranks, equal weights)
E_=[s for s in rows if rows[s]['pop'][0]>=1000]
def pct(vals):
    v=np.array(vals,float); o=v.argsort().argsort(); 
    # average ranks for ties
    r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0]; r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',need='hdb12',growth='mix'):
    nc=[100-A[s]['chr_e'] for s in E_]
    nd=[A[s][need] if need!='inc' else -A[s]['inc'] for s in E_] if need!='mix' else None
    ac=AC[acckey]
    MAXP=max(ac[s]['ppc'] for s in E_ if ac.get(s,{}).get('ppc'))
    pp=[ac[s]['ppc'] if ac.get(s,{}).get('ppc') else MAXP*1.5 for s in E_]
    gr1=pct([A[s]['chg'] if (A[s]['pop20'] or 0)>=1000 else 0 for s in E_]); gr2=pct([1000*ucn.get(s,0)/A[s]['pop'] for s in E_])
    gr=gr1 if growth=='pop' else (gr1+gr2)/2
    if need=='mix': ndp=(pct([A[s]['hdb12'] for s in E_])+pct([-A[s]['inc'] for s in E_]))/2
    else: ndp=pct(nd)
    return np.vstack([pct(nc),ndp,pct(pp),gr]).T
C=comps()
G=C.mean(1)
rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261222)
Wt=rng.dirichlet([1,1,1,1],1000)
R=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt])
lo,hi=np.percentile(R,5,axis=0).astype(int),np.percentile(R,95,axis=0).astype(int)
def spear(a,b): 
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600')),('Need = lower household income (planning area)',dict(need='inc')),('Need = both measures',dict(need='mix')),('Growth = population change only',dict(growth='pop'))]:
    g2=comps(**kw).mean(1); top=set(np.argsort(-G)[:33]); top2=set(np.argsort(-g2)[:33])
    sens[name]=[round(spear(G,g2),3),len(top&top2)]
drop={}
for i,nm in enumerate(['Not Christian','Need','People per church','Growth']):
    g2=np.delete(C,i,1).mean(1); drop['Without '+nm.lower()]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:33])&set(np.argsort(-g2)[:33]))]
N=len(E_)
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True]
    rows[s]['_gr']=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]]
# robust: in the top fifth (by rank) under 90% of weightings
top5=N//5
for i,s in enumerate(E_):
    rows[s]['_cc']='l' if hi[i]<=top5 else ''
print('index subzones',N,'robust top',sum(1 for s in E_ if rows[s]['_cc']))
print('sensitivity',sens,drop)
# ---------- subzone features
feats=[];bypa={}
for f in szf:
    p=f['properties'];sid=p['SUBZONE_C'];a=A.get(sid)
    g=shape(f['geometry']).simplify(0.00012,preserve_topology=True)
    gj=json.loads(json.dumps(mapping(g)),parse_float=lambda x:round(float(x),5))
    pop=a['pop'] if a else 0
    m=rows.get(sid,{})
    pr=dict(id=sid,n=T(p['SUBZONE_N']),b=T(p['PLN_AREA_N']),r=T(p['REGION_N']).replace(' Region',''),res=bool(pop and pop>=100),m={k:v for k,v in m.items() if not k.startswith('_')},cc=m.get('_cc',''))
    if '_gr' in m: pr['gr']=m['_gr']
    feats.append(dict(type='Feature',properties=pr,geometry=gj))
pafe=[]
for f in paf:
    g=shape(f['geometry']).simplify(0.0002,preserve_topology=True); c=g.representative_point()
    pafe.append(dict(type='Feature',properties=dict(n=T(f['properties']['PLN_AREA_N']),c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(g)),parse_float=lambda x:round(float(x),5))))
# ---------- layers
routes=json.load(open(W+'osm/routes.json'))
LC={'JRL':'#0099aa'}
lines=[];seen=set()
for r in routes:
    ref=r.get('ref') or ''; col=r.get('colour') or LC.get(ref) or ('#748477' if r.get('route')=='light_rail' else '#555')
    key=ref or r['name']
    for sg in r['segs']:
        k=(key,tuple(sg[0]),tuple(sg[-1]))
        if k in seen: continue
        seen.add(k); lines.append((key,col,[[round(x,5),round(y,5)] for x,y in sg]))
# merge segments by line
L2=collections.defaultdict(lambda:{'c':None,'g':[]})
for k,c,g in lines: L2[k]['c']=c; L2[k]['g'].append(g)
LINES=[dict(n=k,c=v['c'],g=v['g']) for k,v in L2.items()]
# stations: LTA exits grouped by station
ex=json.load(open(W+'raw/mrt_exit.geojson'))['features']
st=collections.defaultdict(list)
for f in ex:
    x,y=f['geometry']['coordinates'][:2]; st[f['properties']['STATION_NA']].append((y,x))
osmst=json.load(open(W+'osm/stations.json'))
def lines_at(la,lo):
    out=set()
    for L in LINES:
        for g in L['g']:
            for x,y in g[::2]:
                if abs(y-la)<0.0015 and abs(x-lo)<0.0015: out.add(L['n']); break
    return sorted(out)
NAMES={'NSL':'North South','EWL':'East West','NEL':'North East','CCL':'Circle','DTL':'Downtown','TEL':'Thomson-East Coast'}
STS=[]
for nm,pts in st.items():
    la=sum(p[0] for p in pts)/len(pts); lo=sum(p[1] for p in pts)/len(pts)
    nm2=T(re.sub(r'\s+(MRT|LRT)\s+STATION$','',nm.strip()))
    kind='LRT' if 'LRT' in nm else 'MRT'
    ls=lines_at(la,lo)
    STS.append([round(la,5),round(lo,5),nm2,kind+(' · '+', '.join(NAMES.get(l,l) for l in ls if l in NAMES) if ls else ''),1 if kind=='MRT' else 0])
print('stations',len(STS),'lines',len(LINES))
# HDB under construction points, with church count within 500 m
cl=[(c['la'],c['lo']) for c in cong if c['la'] is not None and c['p']!='area']
def n500(la,lo): return sum(1 for a,b in cl if math.hypot((a-la)*110574,(b-lo)*111320)<=500)
HS=[[round(la,5),round(lo,5),'Block '+blk,round(ar),0,'',0,n500(la,lo)] for la,lo,blk,pc,ar,s in ucpts]
# schools: MOE list, Christian by name
PCS=json.load(open(W+'osm/postcodes.json'))
SCH=[]
import sys; sys.path.insert(0,W+'build'); from churches_helpers import norm_street
ADDR=json.load(open(W+'osm/addr.json'))
def addrgeo(a):
    st=norm_street(a or '')
    if not st: return None
    hn=re.match(r'^\s*(?:NO\.?\s+)?([0-9]+[A-Z]?)',a.upper()).group(1)
    return ADDR.get(hn+'|'+st)
MANUAL={'289886':[1.32569,103.81330]}
def pcnear(pc):
    for k in (5,4):
        near=[v for p,v in PCS.items() if p[:k]==pc[:k]]
        if len(near)>=2:
            ys=sorted(v[0] for v in near);xs=sorted(v[1] for v in near)
            if ys[-1]-ys[0]<0.008 and xs[-1]-xs[0]<0.008: return [ys[len(ys)//2],xs[len(xs)//2]]
KW=[('Catholic',0,r"CHIJ|CATHOLIC|\bST\.? |\bSAINT|MARIS STELLA|DE LA SALLE|MONTFORT|CANOSSA|HOLY INNOCENTS|ASSUMPTION|MARYMOUNT|HAI SING|ST\. ANTHONY|ST\. GABRIEL|ST\. HILDA|ST\. MARGARET|ST\. ANDREW|ST\. JOSEPH|ST\. PATRICK|ST\. STEPHEN|ST\. NICHOLAS|ST\. FRANCIS"),
    ('Methodist',1,r'METHODIST|ANGLO-CHINESE|FAIRFIELD'),('Anglican',2,r"ANGLICAN|CHRIST CHURCH|\bST\.? HILDA|\bST\.? ANDREW|\bST\.? MARGARET"),('Presbyterian',3,r'PRESBYTERIAN')]
ANG={'ST. HILDA\'S PRIMARY SCHOOL','ST. HILDA\'S SECONDARY SCHOOL','ST. ANDREW\'S JUNIOR SCHOOL','ST. ANDREW\'S SECONDARY SCHOOL','ST. MARGARET\'S PRIMARY SCHOOL','ST. MARGARET\'S SCHOOL (SECONDARY)','ST. MARGARET\'S SECONDARY SCHOOL'}
for r in csv.DictReader(open(W+'raw/schools.csv')):
    nm=r['school_name'].upper()
    cat=None
    if nm in ANG or re.search(KW[2][2],nm): cat=2
    elif re.search(KW[1][2],nm): cat=1
    elif re.search(KW[3][2],nm): cat=3
    elif re.search(KW[0][2],nm): cat=0
    if cat is None: continue
    pc=r['postal_code'].zfill(6); g=addrgeo(r['address']) or PCS.get(pc) or pcnear(pc)
    if not g: print('school no coords',nm,pc); continue
    SCH.append([round(g[0],5),round(g[1],5),T(nm).replace('Chij','CHIJ'),cat,r['mainlevel_code'].title(),r['type_code'].title(),pc])
# seminaries and Bible colleges from the charity register
chx=json.load(open(W+'chx.json'))['charityInfosData']
SEM=[]
import os
for x in chx:
    nm=(x.get('CharityIPCName') or '').strip()
    if x.get('CharityStatus')=='Deregistered': continue
    if not re.search(r'seminary|theolog|bible college|bible school|school of theology|graduate school of theology|bible institute',nm,re.I): continue
    u=x['UENNo']
    pf=W+'prof/'+str(u)+'.json'
    if not os.path.exists(pf): continue
    d=json.load(open(pf)); m=re.search(r'(\d{6})\s*$',d.get('Address') or '')
    g=(MANUAL.get(m.group(1)) or PCS.get(m.group(1)) or addrgeo(d.get('Address')) or pcnear(m.group(1))) if m else None
    if any(x[2].startswith('Singapore Bible College') for x in SEM) and 'BIBLE COLLEGE' in nm.upper() and 'SINGAPORE' in nm.upper(): continue
    nm=re.sub(r'\s+(LIMITED|LTD\.?)$','',nm,flags=re.I)
    if not g: print('seminary no coords',nm); continue
    SEM.append([round(g[0],5),round(g[1],5),T(nm),4,'Theological college or seminary','Registered charity',m.group(1)])
print('schools',len(SCH),collections.Counter(s[3] for s in SCH),'seminaries',len(SEM),[s[2] for s in SEM])
D=dict(nta=dict(type='FeatureCollection',features=feats),boro=pafe,fam=CH['fam'],cong=[{k:v for k,v in c.items() if k not in('szid','osm','office','reg','status')}|({'off':1} if c['office'] else {}) for c in cong],
   lay=dict(lines=LINES,st=STS,hs=HS,sch=SCH+SEM),
   gap=dict(n=N,sens=sens,drop=drop,top5=top5))
json.dump(D,open(W+'D.json','w'),separators=(',',':'))
print('D size',os.path.getsize(W+'D.json'))
