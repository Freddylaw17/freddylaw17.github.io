# Assemble the D object for auckland/index.html: 626 SA2 areas + measures, churches, layers, Gap Index.
import json,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/akl/work/';O='/tmp/akl/'
A=json.load(open(W+'areas.json'));CH=json.load(open(W+'churches.json'));cong=CH['cong'];FAM=CH['fam']
AC={k:json.load(open(W+'access.json'))[k] for k in ('800','1200','1600')}
feats=A['features']
# ---- churches
out=[];cnt=collections.Counter();ids=set()
for i,c in enumerate(cong):
    cid=c['ti']+'%04d'%i
    d=dict(id=cid,n=c['n'],g=c['g'],fm=c['fm'],dn=c['dn'],a=c['a'] if c['p']!='area' else '',z=c['z'] if c['p']!='area' else '',b=c['b'],nt=c['nt'],la=round(c['la'],6) if c['la'] is not None else None,lo=round(c['lo'],6) if c['lo'] is not None else None,p=c['p'],
           w=c['w'] if c['w'] and re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',c['w'],re.I) else '',t=c['t'],tb='name',ti=c['ti'],ev='osm' if c['ev'] else '',lt=c['L'],L=c['L'],lb='Read from the church\u2019s name',sub='')
    if d['w'] and not d['w'].lower().startswith('http'): d['w']='http://'+d['w']
    if c.get('nw'): d['nw']=c['nw'];d['nws']=c['nws']
    out.append(d)
    if c['sa']: cnt[c['sa']]+=1
    if c.get('ch'): d['ch']=c['ch']
    if c.get('legal') and c['legal'].lower()!=c['n'].lower(): d['lg']=c['legal']
E_=[f['properties']['id'] for f in feats if f['properties']['res']];M0={f['properties']['id']:f['properties']['m0'] for f in feats}
Rn=lambda v:None if v is None else round(v,2)
rows={}
for f in feats:
    p=f['properties'];m0=p['m0'];sid=p['id'];ok=p['res'];ac=AC['1200'].get(sid,{});pop=m0['pop'] or 0
    m={k:[Rn(v),None,ok and v is not None] for k,v in m0.items() if k not in('p18','dens')}
    m['pop']=[int(pop),None,ok];m['p18']=[int(m0['p18']),None,ok]
    m['ch']=[Rn(1e4*cnt.get(sid,0)/pop) if pop else None,None,ok]
    m['ppc']=[Rn(ac.get('ppc')) if ac.get('ppc') else None,None,ok];m['beyond']=[Rn(ac.get('beyond')),None,ok and ac.get('beyond') is not None]
    rows[sid]=m
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',need='mix',grow='grow'):
    nc=[100-M0[s]['chr'] for s in E_];ac=AC[acckey];MAXP=max(ac[s]['ppc'] for s in E_ if ac.get(s,{}).get('ppc'))
    pp=[ac[s]['ppc'] if ac.get(s,{}).get('ppc') else MAXP*1.5 for s in E_]
    gr=pct([M0[s]['grow'] or 0 for s in E_])
    if need=='mix': nd=pct([M0[s]['dep'] or 0 for s in E_])
    elif need=='both': nd=(pct([M0[s]['crowd'] or 0 for s in E_])+pct([M0[s]['soc'] or 0 for s in E_]))/2
    else: nd=pct([M0[s][need] or 0 for s in E_])
    return np.vstack([pct(nc),nd,pct(pp),gr]).T
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261224);Wt=rng.dirichlet([1,1,1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt]);lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15);sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600')),('Need = household crowding only',dict(need='crowd')),('Need = social housing only',dict(need='soc')),('Need = crowding and social housing',dict(need='both')),('Need = households with no car',dict(need='nocar'))]:
    g2=comps(**kw).mean(1);sens[name]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
drop={}
for i,nm in enumerate(['Not Christian','Need','Residents per church','Growth']):
    g2=np.delete(C,i,1).mean(1);drop['Without '+nm.lower()]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CC={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True];GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]];CC[s]='l' if hi[i]<=top5 else ''
NM={f['properties']['id']:f['properties']['n'] for f in feats}
print('ranked',N,'robust',sum(1 for v in CC.values() if v),'sens',sens,drop)
print('top12',[(NM[s],GR[s][:3]) for s in sorted(GR,key=lambda s:GR[s][0])[:12]])
NF=[]
for f in feats:
    p=f['properties'];sid=p['id'];g=json.loads(json.dumps(shape(f['geometry']).simplify(0.00008).__geo_interface__),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['n'],b=p['b'],r='',res=p['res'],m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
BO=[]
for la in sorted({f['properties']['b'] for f in feats}):
    u=unary_union([shape(f['geometry']).buffer(0) for f in feats if f['properties']['b']==la]).simplify(0.0004)
    c=u.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=la,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda x:round(float(x),5))))
CO=unary_union([shape(f['geometry']).buffer(0) for f in feats]).buffer(0.003)
# ---- layers: AT train lines and ferry routes from OSM route relations; stations and ferry terminals
R=json.load(open(O+'osm_routes.json'));LINES=[];seen=set()
def col(t):
    n=(t.get('name') or '');net=t.get('network') or ''
    if t['route']=='ferry': return ('Ferry routes','#00a3b4') if (net=='AT' or 'AT' in net) else (None,None)
    if 'East West' in n: return 'East West Line','#8cc63f'
    if 'South City' in n: return 'South City Line','#c43b2f'
    if 'Onehunga West' in n: return 'Onehunga West Line','#00aeef'
    if 'Te Huia' in n: return 'Te Huia (to Hamilton)','#555b6e'
    return None,None
for r in R:
    if r['route'] not in('train','ferry'): continue
    nm,c=col(r)
    if not nm: continue
    for sg in r['segs']:
        k=(nm,tuple(map(tuple,sg[:2])))
        if k in seen or len(sg)<2: continue
        seen.add(k)
        ls=LineString(sg)
        if not CO.intersects(ls): continue
        LINES.append((nm,c,[[round(x,4),round(y,4)] for x,y in ls.simplify(0.00015).coords]))
L2={}
for nm,c,g in LINES: L2.setdefault((nm,c),[]).append(g)
LY=[dict(n=nm,c=c,g=g) for (nm,c),g in L2.items()]
ST=[];sn=set()
for la,lo_,nm,rw,stt,net,op in json.load(open(O+'osm_stations.json')):
    if not nm or not CO.contains(Point(lo_,la)) or (nm,rw=='ferry') in sn: continue
    kind='Ferry terminal' if rw=='ferry' else 'Train station'
    nm=re.sub(r'\s+(Train Station|Station|Ferry Terminal|Passenger Ferry Terminal)$','',nm)
    sn.add((nm,rw=='ferry'));ST.append([round(la,5),round(lo_,5),nm,kind,1 if kind=='Train station' else 0])
SCH=[]
for la,lo_,t in json.load(open(O+'osm_schools.json')):
    nm=t.get('name') or '';den=(t.get('denomination') or t.get('religion') or '').lower();am=t.get('amenity')
    if not nm or not CO.contains(Point(lo_,la)): continue
    if am=='school':
        if den in('roman_catholic','catholic') or re.search(r'catholic|sacred heart|marist|st mary\'?s|st joseph\'?s|st patrick\'?s|st peter\'?s college|st paul\'?s college|our lady|holy cross|st therese|st anne\'?s|st mark\'?s school|carmel|baradene|mcauley|liston|de la salle|marcellin|aquinas|edmund rice|st dominic|st thomas|st michael\'?s|good shepherd|st leo|st francis|st john the evangelist|st joachim|st ignatius|st pius|xavier|bayview|holy family|monte cecilia',nm,re.I) and not re.search(r'anglican|kings|king\'s|dilworth|diocesan|st cuthbert|st kentigern',nm,re.I): cat=0
        elif den=='anglican' or re.search(r'diocesan|king\'?s college|kings school|st john\'?s college|dilworth|anglican',nm,re.I): cat=1
        elif den or re.search(r'christian|adventist|baptist|presbyterian|st kentigern|st cuthbert|lutheran|wesley|methodist|kristin|carey|bible',nm,re.I): cat=2
        else: continue
        SCH.append([round(la,5),round(lo_,5),nm,cat,'School',{0:'Catholic special character',1:'Anglican special character',2:'Other Christian special character'}[cat],''])
    elif re.search(r'theolog|seminary|bible college|laidlaw|carey baptist college|good shepherd college|st john\'?s college|vision college|alphacrucis|bcnz|eastwest college|grace theological|faith bible',nm,re.I):
        SCH.append([round(la,5),round(lo_,5),nm,3,'College','',''])
print('lines',[(l['n'],len(l['g'])) for l in LY],'stations',len(ST),collections.Counter(s[3] for s in ST),'schools',collections.Counter(s[3] for s in SCH),[s[2] for s in SCH if s[3]==3],[s[2] for s in SCH if s[3]==0][:20])
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LY,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:json.load(open(W+'access.json'))[k+'_all'] for k in ('800','1200','1600')})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'),'churches',len(out),'placed',sum(1 for d in out if d['la'] is not None))
