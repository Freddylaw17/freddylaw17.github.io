# Assemble the D object for toronto/index.html: neighbourhoods + measures, churches, layers, Gap Index.
import json,pickle,re,csv,collections,numpy as np,geopandas as gpd
from shapely.geometry import shape,Point,LineString
from shapely.strtree import STRtree
W='/tmp/tor/work/';R='/tmp/tor/raw/'
A=json.load(open(W+'areas.json'));BO=json.load(open(W+'boro.json'))
CH=json.load(open(W+'churches.json'));cong=CH['cong'];FAM=CH['fam'];FN={k:n for k,n,_ in FAM}
AC={'1200':json.load(open(W+'access.json')),'800':json.load(open(W+'access_800.json')),'1600':json.load(open(W+'access_1600.json'))}
feats=A['features'];polys=[shape(f['geometry']) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
# ---- development pipeline (City Planning): proposed homes geocoded on City address points
IDX=pickle.load(open(W+'addr_idx.pkl','rb'))
import importlib.util
spec=importlib.util.spec_from_file_location('cg','/tmp/tor/build/cra_geo_fn.py');cg=importlib.util.module_from_spec(spec);spec.loader.exec_module(cg)
PIPE=collections.Counter();BUILT=collections.Counter();pc=collections.Counter()
for x in csv.DictReader(open(R+'pipe.csv')):
    u=float(x['Proposed Residential Units'] or 0)
    if u<=0: continue
    p=cg.parse(x['Address'].split(',')[0].split('&')[0].strip())
    g=IDX.get(p) if p else None
    if not g: pc['ungeocoded units']+=u;continue
    a=where(g[0],g[1])
    if not a: continue
    if x['Pipeline Status']=='Built': BUILT[a['id']]+=u
    else: PIPE[a['id']]+=u
    pc['geocoded units']+=u
print('pipeline',pc)
# ---- churches
out=[];cnt=collections.Counter();ids=set()
for c in cong:
    a=where(c['la'],c['lo']) if c['la'] is not None else None
    regs=c['reg']
    cid=('r'+regs[0]['bn'][:9]) if regs else c['src_osm']
    while cid in ids: cid+='x'
    ids.add(cid)
    dn=''
    if regs: dn='Registered charity: '+'; '.join((f"{r['acct']}, held by {r['n']}" if r['acct'].lower()!=r['n'].lower() else r['n'])+f" (BN {r['bn']})" for r in regs[:3])+(' and %d more'%(len(regs)-3) if len(regs)>3 else '')
    rev=max([r['rev'] or 0 for r in regs],default=0);yr=max([r['yr'] for r in regs if r.get('rev')],default=None)
    d=dict(id=cid,n=c['n'],g=c['g'],fm=FN[c['g']],dn=dn,a=c['a'] if c['p']!='area' else '',z=c['z'],b=a['b'] if a else '',nt=a['n'] if a else '',la=c['la'],lo=c['lo'],p=c['p'],
           w=c['w'] if c['w'] and re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',c['w'],re.I) else '',t={'C':'Catholic','O':'Orthodox and Eastern'}.get(c['g'],'Protestant and other'),tb='name',ti=c['ti'],ev='osm' if c['src_osm'] else '',lt=c['L'],lb='Read from the church\u2019s name',sub=(c.get('hood','') if c['p']=='area' else ''))
    if d['w'] and not d['w'].lower().startswith('http'): d['w']='http://'+d['w']
    if rev>0: d['rev']=round(rev);d['ry']=yr
    if c.get('nw'): d['nw']=c['nw'];d['nws']=c['nws']
    out.append(d)
    if a: cnt[a['id']]+=1
print('churches',len(out),'placed',sum(1 for d in out if d['la'] is not None))
rows={};Rn=lambda v:None if v is None else round(v,2)
for f in feats:
    p=f['properties'];m0=p['m0'];sid=p['id'];ok=p['res'];ac=AC['1200'].get(sid,{});pop=m0['pop'] or 0
    m0['pipe']=round(100*PIPE[sid]/pop,2) if pop else None;m0['built']=round(100*BUILT[sid]/pop,2) if pop else None
    m={k:[Rn(v),None,ok and v is not None] for k,v in m0.items()}
    m['pop']=[pop,None,ok];m['ch']=[Rn(1e4*cnt.get(sid,0)/pop) if pop else None,None,ok]
    m['ppc']=[Rn(ac.get('ppc')) if ac.get('ppc') else None,None,ok];m['beyond']=[Rn(ac.get('beyond')),None,ok and ac.get('beyond') is not None]
    rows[sid]=m
E_=[f['properties']['id'] for f in feats if f['properties']['res']];M0={f['properties']['id']:f['properties']['m0'] for f in feats}
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',need='lim',grow='pipe'):
    nc=[100-M0[s]['chr'] for s in E_];ac=AC[acckey];MAXP=max(ac[s]['ppc'] for s in E_ if ac.get(s,{}).get('ppc'))
    pp=[ac[s]['ppc'] if ac.get(s,{}).get('ppc') else MAXP*1.5 for s in E_]
    gr=pct([M0[s][grow] or 0 for s in E_]) if grow!='both' else (pct([M0[s]['pipe'] or 0 for s in E_])+pct([M0[s]['built'] or 0 for s in E_]))/2
    if need=='lim': nd=pct([M0[s]['lim'] for s in E_])
    elif need=='soc': nd=pct([M0[s]['soc'] or 0 for s in E_])
    elif need=='inc': nd=pct([-(M0[s]['inc'] or 0) for s in E_])
    else: nd=(pct([M0[s]['lim'] for s in E_])+pct([M0[s]['soc'] or 0 for s in E_]))/2
    return np.vstack([pct(nc),nd,pct(pp),gr]).T
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261222);Wt=rng.dirichlet([1,1,1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt]);lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15);sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600')),('Need = subsidized housing share',dict(need='soc')),('Need = lower household income',dict(need='inc')),('Need = low income and subsidized housing together',dict(need='mix')),('Growth = homes built 2021–2025 and proposed',dict(grow='both'))]:
    g2=comps(**kw).mean(1);sens[name]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
drop={}
for i,nm in enumerate(['Not Christian','Need','Residents per church','Growth']):
    g2=np.delete(C,i,1).mean(1);drop['Without '+nm.lower()]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CC={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True];GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]];CC[s]='l' if hi[i]<=top5 else ''
print('ranked',N,'robust',sum(1 for v in CC.values() if v),'sens',sens,drop)
print('top10',[ (feats[[f['properties']['id'] for f in feats].index(s)]['properties']['n'],GR[s][:3]) for s in sorted(GR,key=lambda s:GR[s][0])[:12]])
NF=[]
for f in feats:
    p=f['properties'];sid=p['id'];g=json.loads(json.dumps(f['geometry']),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['n'],b=p['b'],r=p['r'],res=p['res'],m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
for b in BO: b['geometry']=json.loads(json.dumps(b['geometry']),parse_float=lambda x:round(float(x),5))
# ---- layers
o=pickle.load(open(W+'osm.pkl','rb'))
city=gpd.read_file(R+'former.geojson').dissolve().geometry.iloc[0].buffer(0.01)
LINES=[];seen=set();COL={'1':'#F8C300','2':'#00923F','4':'#A21A68','5':'#F7931E','6':'#959595'}
for rid,t,ws in o['rel']:
    net=t.get('network') or '';ref=t.get('ref') or '';rt=t.get('route')
    if not ((net=='TTC' and rt in('subway','light_rail')) or net in('GO Transit','UP Express')): continue
    key=(net,ref);geo=[]
    for w in ws:
        if w in o['railw'] and (key,w) not in seen:
            seen.add((key,w));cs=o['railw'][w][0]
            if any(city.contains(Point(x[1],x[0])) for x in cs[::max(1,len(cs)//3)]): geo.append([[x[1],x[0]] for x in cs])
    if geo:
        gg=[[[round(x,4),round(y,4)] for x,y in LineString(q).simplify(0.00015).coords] for q in geo if len(q)>1]
        nm=('Line '+ref if net=='TTC' else (ref+' (GO)' if net=='GO Transit' else 'UP Express'))
        LINES.append(dict(n=nm,c=COL.get(ref) if net=='TTC' else (t.get('colour') or '#2E7D32'),g=gg))
ST=[];sn=set()
for la,lo,t in o['st']:
    nm=t.get('name');net=t.get('network') or ''
    if not nm or not city.contains(Point(lo,la)) or nm in sn: continue
    if t.get('station')=='subway' or 'subway' in net.lower(): kind='Subway station'
    elif t.get('station')=='light_rail' or 'LRT' in net: kind='LRT stop'
    elif 'GO' in net or 'UP' in net or 'VIA' in net: kind='GO or UP station'
    else: continue
    sn.add(nm);ST.append([round(la,5),round(lo,5),re.sub(r'\s+(Station|GO|LRT)$','',nm),kind,1 if kind=='Subway station' else 0])
SCH=[]
for f in json.load(open(R+'sch.geojson'))['features']:
    p=f['properties'];g=f['geometry']['coordinates'];g=g[0] if isinstance(g[0],list) else g
    nm=p['NAME'].title().replace("'S ","'s ");ty=p['SCHOOL_TYPE_DESC']
    if ty in('English Separate','French Separate'): cat=0
    elif ty=='Private' and re.search(r'christian|catholic|adventist|baptist|lutheran|mennonite|bible|calvin|covenant|anglican|holy|\bst\.? |saint|crescent school|grace|faith|cornerstone|trinity|providence|redeemer|brebeuf|loretto|de la salle|michael|marian|mary|our lady|madonna|regiopolis',nm,re.I) and not re.search(r'montessori|islam|jewish|hebrew|torah|hindu|sikh|muslim|al-|yeshiva|jesse ketchum',nm,re.I): cat=1 if re.search('catholic|loretto|de la salle|michael|brebeuf|holy|marian|our lady|mary|madonna|regiopolis',nm,re.I) else 2
    elif ty in('University','College') and re.search(r'wycliffe|knox|emmanuel|trinity college|regis|st\.? michael|tyndale|seminary|theolog|bible|baptist|redeemer|ministry|victoria university',nm,re.I): cat=3
    else: continue
    SCH.append([round(g[1],5),round(g[0],5),nm,cat,'School' if cat<3 else 'College',ty,''])
for la,lo,t in [(x[2],x[3],x[4]) for x in o['sch']]:
    nm=t.get('name') or ''
    if t.get('amenity') in('college','university') and re.search(r'wycliffe|knox college|emmanuel college|regis college|tyndale|seminary|theolog|bible college|school of theology',nm,re.I) and city.contains(Point(lo,la)) and not any(s[2]==nm for s in SCH):
        SCH.append([round(la,5),round(lo,5),nm,3,'College','',''])
print('lines',len(LINES),[l['n'] for l in LINES],'stations',len(ST),'schools',collections.Counter(s[3] for s in SCH),[s[2] for s in SCH if s[3]==3])
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
