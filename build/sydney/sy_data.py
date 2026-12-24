# Assemble the D object for sydney/index.html: areas + measures, churches, layers, Gap Index.
import json,pickle,re,csv,collections,numpy as np,geopandas as gpd
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
W='/tmp/syd/work/'
A=json.load(open(W+'areas.json'));BO=json.load(open(W+'boro.json'))
CH=json.load(open(W+'churches.json'));cong=CH['cong'];FAM=CH['fam'];FN={k:n for k,n,_ in FAM}
AC={'1200':json.load(open(W+'access.json')),'800':json.load(open(W+'access_800.json')),'1600':json.load(open(W+'access_1600.json'))}
feats=A['features'];polys=[shape(f['geometry']) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    return None
# ---- AIS 2024 figures by ABN
AIS={}
for r in csv.DictReader(open('/tmp/syd/raw/ais24.csv',encoding='utf-8-sig',errors='replace')):
    def f(k):
        try: return float(r.get(k) or 0)
        except: return 0
    AIS[r['abn']]=dict(rev=f('total revenue'),vol=f('staff - volunteers'),fte=f('total full time equivalent staff'),act=r.get('conducted activities',''),brc=r.get('basic religious charity',''))
# ---- churches
TRAD={'C':'Catholic','O':'Orthodox and Eastern'}
out=[];cnt=collections.Counter();ids=set()
for c in cong:
    a=where(c['la'],c['lo']) if c['la'] is not None else None
    if c['la'] is not None and not a: continue   # outside Greater Sydney
    regs=c['reg']
    cid=('r'+regs[0]['abn']) if regs else c['src_osm']
    while cid in ids: cid+='x'
    ids.add(cid)
    dn=''
    if regs:
        dn='Registered charity: '+'; '.join(f"{r['n']} (ABN {r['abn']})" for r in regs[:3])+(' and %d more'%(len(regs)-3) if len(regs)>3 else '')
    ais=[AIS[r['abn']] for r in regs if r['abn'] in AIS]
    rev=max([x['rev'] for x in ais],default=0)
    vol=max([x['vol'] for x in ais],default=0)
    est=min([int(r['est'][-4:]) for r in regs if re.match(r'.*\d{4}$',r.get('est') or '')],default=None)
    if est and est<1788: est=None
    size=next((r['size'] for r in regs if r.get('size')),'')
    inactive=bool(ais) and all(x['act']=='n' for x in ais)
    d=dict(id=cid,n=c['n'],g=c['g'],fm=FN[c['g']],dn=dn,a=c['a'] if c['p']!='area' else '',z=c['z'],b=a['b'] if a else '',nt=a['n'] if a else '',la=c['la'],lo=c['lo'],p=c['p'],w=c['w'] if c['w'] and re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',c['w'],re.I) else '',
           t=TRAD.get(c['g'],'Protestant and other'),tb='name',ti=c['ti'],ev='osm' if c['src_osm'] else '',lt=c['L'],lb='Read from the church\u2019s name',sub=(c['a'] if c['p']=='area' else ''))
    if d['w'] and not d['w'].lower().startswith('http'): d['w']='http://'+d['w']
    if est: d['est']=est
    if size: d['sz']=size
    if rev>0: d['rev']=round(rev)
    if vol>0: d['vol']=int(vol)
    if inactive: d['ina']=1
    out.append(d)
    if a: cnt[a['id']]+=1
print('churches',len(out),'placed',sum(1 for d in out if d['la'] is not None))
# ---- measures + gap
rows={}
R=lambda v:None if v is None else round(v,2)
for f in feats:
    p=f['properties'];m0=p['m0'];sid=p['id'];ok=p['res'];ac=AC['1200'].get(sid,{})
    pop=m0['pop'] or 0
    m={k:[R(v),None,ok and v is not None] for k,v in m0.items()}
    m['pop']=[pop,None,ok]
    m['ch']=[R(1e4*cnt.get(sid,0)/pop) if pop else None,None,ok]
    m['disd']=[11-m0['irsdd'] if m0['irsdd'] else None,None,ok and bool(m0['irsdd'])]
    m['ppc']=[R(ac.get('ppc')) if ac.get('ppc') else None,None,ok]
    m['beyond']=[R(ac.get('beyond')),None,ok and ac.get('beyond') is not None]
    rows[sid]=m
E_=[f['properties']['id'] for f in feats if f['properties']['res'] and f['properties']['m0']['irsd'] is not None and f['properties']['m0']['chr'] is not None]
M0={f['properties']['id']:f['properties']['m0'] for f in feats}
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',need='irsd'):
    nc=[100-M0[s]['chr'] for s in E_]
    ac=AC[acckey];MAXP=max(ac[s]['ppc'] for s in E_ if ac.get(s,{}).get('ppc'))
    pp=[ac[s]['ppc'] if ac.get(s,{}).get('ppc') else MAXP*1.5 for s in E_]
    gr=pct([M0[s]['chg'] if M0[s]['chg'] is not None else 0 for s in E_])
    if need=='irsd': nd=pct([-M0[s]['irsd'] for s in E_])
    elif need=='soc': nd=pct([M0[s]['soc'] or 0 for s in E_])
    elif need=='inc': nd=pct([-(M0[s]['inc'] or 0) for s in E_])
    else: nd=(pct([-M0[s]['irsd'] for s in E_])+pct([M0[s]['soc'] or 0 for s in E_]))/2
    return np.vstack([pct(nc),nd,pct(pp),gr]).T
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261222);Wt=rng.dirichlet([1,1,1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt])
lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15)
sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600')),('Need = social housing share',dict(need='soc')),('Need = lower household income',dict(need='inc')),('Need = SEIFA and social housing together',dict(need='mix'))]:
    g2=comps(**kw).mean(1);sens[name]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
drop={}
for i,nm in enumerate(['Not Christian','Need','Residents per church','Growth']):
    g2=np.delete(C,i,1).mean(1);drop['Without '+nm.lower()]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CC={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True]
    GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]]
    CC[s]='l' if hi[i]<=top5 else ''
print('ranked',N,'robust',sum(1 for v in CC.values() if v),'sens',sens,drop)
NF=[]
for f in feats:
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(f['geometry']),parse_float=lambda x:round(float(x),4))
    pr=dict(id=sid,n=p['n'],b=p['b'],r=p['r'],res=p['res'],m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
for b in BO: b['geometry']=json.loads(json.dumps(b['geometry']),parse_float=lambda x:round(float(x),5))
# ---- layers
o=pickle.load(open(W+'osm.pkl','rb'))
gs=gpd.read_file(W+'sa2/SA2_2021_AUST_GDA2020.shp',where="GCC_CODE21='1GSYD'").dissolve().geometry.iloc[0].buffer(0.01)
LINES=[];seen=set()
for rid,t,ws in o['rel']:
    net=t.get('network') or '';ref=t.get('ref') or ''
    if not (net in('Sydney Trains','Sydney Metro','Sydney Light Rail') or (net=='NSW TrainLink' and ref in('BMT','CCN','SCO','SHL'))) or ref=='LX': continue
    key=(net,ref)
    geo=[]
    for w in ws:
        if w in o['railw'] and (key,w) not in seen:
            seen.add((key,w));cs=o['railw'][w][0]
            if any(gs.contains(Point(x[1],x[0])) for x in cs[::max(1,len(cs)//3)]): geo.append([[x[1],x[0]] for x in cs])
    if geo:
        from shapely.geometry import LineString
        gg=[[[round(x,4),round(y,4)] for x,y in LineString(q).simplify(0.00015).coords] for q in geo if len(q)>1]
        LINES.append(dict(n=ref,c=t.get('colour') or '#555',g=gg))
ST=[];sn=set()
for la,lo,t in o['st']:
    nm=t.get('name');net=t.get('network') or ''
    if not nm or not gs.contains(Point(lo,la)) or nm in sn: continue
    if t.get('station')=='light_rail' or 'Light Rail' in net: kind='Light rail stop'
    elif 'Metro' in net or t.get('station')=='subway': kind='Metro station'
    elif net in('Sydney Trains','NSW TrainLink',''): kind='Train station'
    else: continue
    sn.add(nm);ST.append([round(la,5),round(lo,5),re.sub(r'\s+(Station|Light Rail Stop|Light Rail)$','',nm),kind,1 if kind=='Metro station' else 0])
SCH=[]
for typ,i,la,lo,t in o['sch']:
    nm=t.get('name') or ''
    if t.get('amenity')!='school' or not nm or not gs.contains(Point(lo,la)): continue
    s=nm+' '+(t.get('denomination') or '')
    if re.search(r'catholic|\bst\.? |saint|marist|de la salle|mercy|loreto|brigidine|our lady|sacred heart|christian brothers|holy|mary mackillop|patrician|santa sophia|good samaritan|edmund rice|corpus christi|bethany college|benilde',s,re.I) and not re.search(r'anglican|grammar',s,re.I) and (t.get('religion')=='christian' or re.search('catholic',s,re.I) or t.get('denomination') in ('catholic','roman_catholic')): cat=0
    elif re.search(r'anglican|\bst\.? (andrew|paul|luke)|barker|shore|tara|abbotsleigh|kings school|the king.?s school|trinity grammar|st catherine|redlands|macarthur anglican|arden|claremont|cranbrook|ascham|ravenswood|sydney church of england|scegs|mlc|pymble ladies|knox grammar|scots college',s,re.I) and t.get('religion')=='christian': cat=1
    elif t.get('religion')=='christian' or re.search(r'christian|lutheran|adventist|baptist|presbyterian|uniting|pentecost',s,re.I): cat=2
    else: continue
    lvl={'primary':'Primary','secondary':'Secondary'}.get(t.get('isced:level',''),'')
    SCH.append([round(la,5),round(lo,5),nm,cat,lvl or 'School','',''])
# theological colleges: charities on the register
reg=list(csv.DictReader(open('/tmp/syd/raw/acnc.csv',encoding='utf-8-sig')))
gidx=pickle.load(open(W+'gnaf_idx.pkl','rb'))
import importlib.util
spec=importlib.util.spec_from_file_location('gc','/tmp/syd/build/geocode_parse.py');gc=importlib.util.module_from_spec(spec);spec.loader.exec_module(gc)
SAL=pickle.load(open(W+'sal_gsyd.pkl','rb'))
for r in reg:
    nm=r['Charity_Legal_Name']
    if r['State']!='NSW' or not re.search(r'theolog|bible college|seminary|missionary and bible|alphacrucis|morling|christ college|catholic institute of sydney|school of ministry|hillsong college',nm,re.I): continue
    if re.search(r'student|alumni|fund|foundation|society|association|union|trust\b|old boys|scholarship|library',nm,re.I): continue
    town=r['Town_City'].upper().strip()
    if town not in SAL: continue
    p=gc.parse(r['Address_Line_1']+' '+r['Address_Line_2']);g=gidx.get((p[0],p[1],town)) if p else None
    if not g: continue
    if re.search(r'bequest|committee',nm,re.I): continue
    nm=re.sub(r'\s+(Limited|Ltd\.?|Incorporated|Inc\.?|Council)$','',nm,flags=re.I)
    if nm.isupper(): nm=nm.title()
    if any(x[2]==nm for x in SCH): continue
    SCH.append([round(float(g[0]),5),round(float(g[1]),5),nm,3,'Theological college','Registered charity',''])
print('lines',len(LINES),'stations',len(ST),'schools',collections.Counter(s[3] for s in SCH),[s[2] for s in SCH if s[3]==3])
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
