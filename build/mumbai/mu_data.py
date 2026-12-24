# Assemble D for mumbai/index.html: 227 wards + measures, churches, layers, two-part Church Presence Gap Index.
import json,pickle,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/mum/work/'
A=json.load(open(W+'areas.json'));BO=json.load(open(W+'boro.json'));CH=json.load(open(W+'churches.json'))
AC=json.load(open(W+'access.json'));SP=json.load(open(W+'slumpop.json'))['share']
FAM=[['C','Catholic','#b23a3a'],['O','Orthodox and Eastern','#8a6d1f'],['M','Mar Thoma','#a0522d'],['E','Church of North India and Anglican','#7d3c98'],['G','Methodist','#2e8b57'],['P','Presbyterian and Reformed','#0f7c86'],['B','Baptist','#d2691e'],['T','Pentecostal and Charismatic','#c2185b'],['I','Independent and other','#455a64']]
FN={k:n for k,n,_ in FAM}
feats=A['features'];polys=[shape(f['geometry']) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    best=min(range(len(polys)),key=lambda i:polys[i].distance(p))
    return feats[best]['properties'] if polys[best].distance(p)<0.003 else None
out=[];cnt=collections.Counter();ids=set()
for c in CH:
    a=where(c['la'],c['lo'])
    if not a: continue
    cid=('p-'+c['slug']) if c['src']=='d' else c['osm']
    while cid in ids: cid+='x'
    ids.add(cid)
    t='Catholic' if c['g']=='C' else 'Orthodox and Eastern' if c['g']=='O' else 'Protestant and other'
    L=c['langs'] if c['src']=='d' else c['L']
    w=c['w'] if c['w'] and re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',c['w'],re.I) else ''
    if w and not w.lower().startswith('http'): w='http://'+w
    d=dict(id=cid,n=c['n'],g=c['g'],fm=FN[c['g']],dn='Archdiocese of Bombay parish' if c['src']=='d' else '',a=c['a'],z=c['z'],b=a['b'],nt=a['n'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=w,t=t,tb='name',ti=c['src'],ev='osm' if c['osm'] else '',lt=L,
           lb='Mass languages listed by the Archdiocese of Bombay' if c['src']=='d' else 'Read from the church\u2019s name',sub=c.get('loc','') if c['p']=='area' else '')
    out.append(d);cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['ti'] for d in out),collections.Counter(d['p'] for d in out))
R=lambda v:None if v is None else round(v,2)
rows={}
for f in feats:
    p=f['properties'];m0=p['m0'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=m0['pop'];ok=p['res']
    m=dict(pop=[pop,None,ok],dens=[R(m0['dens']),None,ok],slum=[R(SP[sid]),None,ok],slumland=[R(m0['slum']),None,ok],sc=[R(m0['sc']),None,ok],st=[R(m0['st']),None,ok],
           ch=[R(1e4*cnt.get(sid,0)/pop),None,ok],ppc=[R(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[R(ac.get('beyond')),None,ok])
    rows[sid]=m
E_=[f['properties']['id'] for f in feats if f['properties']['res']]
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',need='pop'):
    ac=AC[acckey];MAXP=max(ac[s]['ppc'] for s in E_ if ac.get(s,{}).get('ppc'))
    pp=[ac[s]['ppc'] if ac.get(s,{}).get('ppc') else MAXP*1.5 for s in E_]
    nd=pct([SP[s] for s in E_]) if need=='pop' else pct([rows[s]['slumland'][0] for s in E_])
    return np.vstack([pct(pp),nd]).T
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261222);Wt=rng.dirichlet([1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt])
lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15);sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600')),('Slum share by land instead of by residents',dict(need='land'))]:
    g2=comps(**kw).mean(1);sens[name]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
drop={}
for i,nm in enumerate(['Residents per church','Slum share']):
    g2=C[:,1-i];drop['Only '+('slum share' if i==0 else 'residents per church')]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CC={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True]
    GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]]
    CC[s]='l' if hi[i]<=top5 else ''
print('ranked',N,'robust',sum(1 for v in CC.values() if v),sens,drop)
NF=[]
for f in feats:
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(shape(f['geometry']).simplify(0.00008).__geo_interface__),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['n'],b=p['b'],r=p['r'],res=p['res'],km2=round(p['m0']['km2'],2),m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
for b in BO: b['geometry']=json.loads(json.dumps(b['geometry']),parse_float=lambda x:round(float(x),5))
# ---- layers
o=pickle.load(open(W+'osm.pkl','rb'))
gm=unary_union(polys).buffer(0.005)
LINES=[];seen=set()
for rid,t,ws in o['rel']:
    net=(t.get('network') or '');ref=t.get('ref') or t.get('name') or ''
    nm=t.get('name') or ''
    if t.get('route') not in ('train','subway','monorail','light_rail'): continue
    if t.get('route')=='train' and ref not in ('W','C','H','TH'): continue
    key=(t.get('route'),ref)
    geo=[]
    for w in ws:
        if w in o['railw'] and (key,w) not in seen:
            seen.add((key,w));cs=o['railw'][w][0]
            if any(gm.contains(Point(x[1],x[0])) for x in cs[::max(1,len(cs)//3)]): geo.append([[x[1],x[0]] for x in cs])
    if geo:
        gg=[[[round(x,4),round(y,4)] for x,y in LineString(q).simplify(0.00015).coords] for q in geo if len(q)>1]
        LN={'2':'Metro Line 2A','W':'Western line','C':'Central line','H':'Harbour line','TH':'Trans-Harbour line'}
        nm2=LN.get(ref) or ('Metro Line '+ref)
        CL={'blue':'#1f63c6','aqua':'#00a6c8','yellow':'#e0b400','red':'#d7261e'}
        ex=next((l for l in LINES if l['n']==nm2),None)
        if ex: ex['g']+=gg
        else: LINES.append(dict(n=nm2,c=CL.get(t.get('colour'),t.get('colour') or '#555'),g=gg))
print('lines',[(l['n'],l['c'],len(l['g'])) for l in LINES])
ST=[];sn=set()
for la,lo,t in o['st']:
    nm=t.get('name:en') or t.get('name')
    if not nm or not gm.contains(Point(lo,la)) or nm in sn or not re.match(r'^[A-Za-z0-9 .()\'/&-]+$',nm): continue
    st=t.get('station') or '';kind='Metro or Monorail station' if st in('subway','monorail','light_rail') or re.search('metro|monorail',(t.get('network') or '')+' '+(t.get('operator') or ''),re.I) else 'Railway station'
    sn.add(nm);ST.append([round(la,5),round(lo,5),re.sub(r'\s+(Railway Station|Station|railway station|Metro Station|metro station)$','',nm),kind,1 if kind.startswith('Metro') else 0])
SCH=[]
for typ,i,la,lo,t in o['sch']:
    nm=t.get('name:en') or t.get('name') or ''
    if not nm or not gm.contains(Point(lo,la)) or not re.match(r'^[A-Za-z0-9 .,()\'’&/-]+$',nm): continue
    if re.search(r'seminary|theolog|bible college|st\.? pius x',nm,re.I): cat=2
    elif re.search(r'\bst\.? |saint|don bosco|convent|holy|our lady|sacred heart|infant jesus|mary immaculate|fatima|carmel|jesus and mary|canossa|villa theresa|stella maris|auxilium|regina pacis|christ the king|good shepherd',nm,re.I) and not re.search(r'st\.? (xavier.s technical|thomas cathedral)',nm,re.I): cat=0
    elif re.search(r'cathedral|john connon|bombay scottish|christ church|methodist|baptist|cni\b|church of north india|christian|bible|gospel|mar thoma|scots',nm,re.I) or t.get('religion')=='christian': cat=1
    else: continue
    if any(x[2]==nm for x in SCH): continue
    SCH.append([round(la,5),round(lo,5),nm,cat,'College' if t.get('amenity') in ('college','university') else 'School','',''])
print('stations',len(ST),'schools',collections.Counter(s[3] for s in SCH),[s[2] for s in SCH if s[3]==2])
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
