# Assemble D for kuala-lumpur/index.html: 52 constituencies + measures, churches, layers, three-part Church Presence Gap Index.
import json,pickle,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/kl/work/'
A=json.load(open(W+'areas.json'));BO=json.load(open(W+'boro.json'));CH=json.load(open(W+'churches.json'));AC=json.load(open(W+'access.json'))
FAM=[['C','Catholic','#b23a3a'],['O','Orthodox and Mar Thoma','#8a6d1f'],['E','Anglican','#7d3c98'],['G','Methodist','#2e8b57'],['L','Lutheran and Basel','#3b6fb6'],['P','Presbyterian and Reformed','#0f7c86'],['B','Baptist','#d2691e'],['V','Brethren, Evangelical Free and SIB','#6b8e23'],['T','Pentecostal and Charismatic','#c2185b'],['A','Seventh-day Adventist','#5d4037'],['I','Independent and other','#455a64']]
FN={k:n for k,n,_ in FAM}
feats=A['features'];polys=[shape(f['geometry']) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    best=min(range(len(polys)),key=lambda i:polys[i].distance(p))
    return feats[best]['properties'] if polys[best].distance(p)<0.003 else None
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:50]
out=[];cnt=collections.Counter();ids=set()
for c in CH:
    a=where(c['la'],c['lo'])
    if not a: continue
    cid=(c['sk']+'-'+slug(c['n'])) if c['ti']=='d' else c['osm']
    while cid in ids: cid+='x'
    ids.add(cid)
    t='Catholic' if c['g']=='C' else 'Orthodox and Eastern' if c['g']=='O' else 'Protestant and other'
    w=c['w'] if c['w'] and re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',c['w'],re.I) else ''
    if w and not w.lower().startswith('http'): w='http://'+w
    if re.search(r'facebook\.com/(profile|people)',w): w=''
    SRCN={'arch':'Archdiocese of Kuala Lumpur parish directory','mcm':'Methodist Church in Malaysia directory','ang':'Anglican Diocese of West Malaysia listing','gpm':'Presbyterian Church in Malaysia list','elcm':'Evangelical Lutheran Church in Malaysia list','sda':'Seventh-day Adventist church finder','bre':'Public list of Brethren assemblies','osm':'OpenStreetMap only'}
    lb={'arch':'Mass languages listed by the Archdiocese of Kuala Lumpur','mcm':'Service languages listed by the Methodist Church in Malaysia','sda':'Languages listed by the Adventist church finder','elcm':'Languages listed by the ELCM'}.get(c['sk'],'Read from the church\u2019s name')
    d=dict(id=cid,n=c['n'],g=c['g'],fm=FN[c['g']],dn=c['dn'],a=c['a'],z=c['z'],b=a['b'],nt=a['n'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=w,t=t,tb='name',ti=c['ti'],sk=c['sk'],src=SRCN[c['sk']],ev='osm' if c['osm'] else '',L=c['L'],lt=c['L'],lb=lb,sub='')
    out.append(d);cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['ti'] for d in out),collections.Counter(d['p'] for d in out))
R=lambda v:None if v is None else round(v,2)
rows={}
for f in feats:
    p=f['properties'];m0=p['m0'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=m0['pop'];ok=p['res']
    m=dict(pop=[pop,None,ok],dens=[R(m0['dens']),None,ok],chr=[R(m0['chr']),None,ok],bumi=[R(m0['bumi']),None,ok],chi=[R(m0['chi']),None,ok],ind=[R(m0['ind']),None,ok],frn=[R(m0['frn']),None,ok],
           rent=[R(m0['rent']),None,ok],inc=[m0['inc'],None,ok],pov=[R(m0['pov']),None,ok],u15=[R(m0['u15']),None,ok],o65=[R(m0['o65']),None,ok],
           ch=[R(1e4*cnt.get(sid,0)/pop),None,ok],chc=[R(1e4*cnt.get(sid,0)/(pop*m0['chr']/100)) if m0['chr'] else None,None,ok],
           ppc=[R(ac.get('ppc')) if ac.get('ppc') else None,None,ok],cppc=[R(ac.get('cppc')) if ac.get('cppc') else None,None,ok],beyond=[R(ac.get('beyond')),None,ok])
    rows[sid]=m
E_=[f['properties']['id'] for f in feats if f['properties']['res']]
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',need='inc',keys=('cppc',)):
    ac=AC[acckey];cols=[]
    for k in keys:
        MX=max(ac[s][k] for s in E_ if ac.get(s,{}).get(k));cols.append(pct([ac[s][k] if ac.get(s,{}).get(k) else MX*1.5 for s in E_]))
    cols.append(pct([-rows[s]['inc'][0] for s in E_]) if need=='inc' else pct([rows[s]['pov'][0] for s in E_]))
    return np.vstack(cols).T
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261223);Wt=rng.dirichlet([1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt])
lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15);sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600')),('Poverty rate instead of household income',dict(need='pov')),('Residents per church added as a third part',dict(keys=('cppc','ppc')))]:
    g2=comps(**kw).mean(1);sens[name]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
drop={}
PN=['Christians per church','lower household income']
for i in range(2):
    g2=C[:,1-i];drop['Only '+PN[1-i]]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CC={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True]
    GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]]
    CC[s]='l' if hi[i]<=top5 else ''
print('ranked',N,'robust',[f['properties']['n'] for f in feats if CC.get(f['properties']['id'])],sens,drop)
NF=[]
for f in feats:
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(shape(f['geometry']).simplify(0.0002).__geo_interface__),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['n'],b=p['b'],r=p['r'],res=p['res'],km2=round(p['m0']['km2'],2),m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
BO2=[]
for b in BO:
    sh=shape(b['geometry']);rp=sh.representative_point()
    BO2.append(dict(type='Feature',properties=dict(n=b['n'],c=[round(rp.y,4),round(rp.x,4)]),geometry=json.loads(json.dumps(sh.simplify(0.0003).__geo_interface__),parse_float=lambda x:round(float(x),5))))
BO=BO2
o=pickle.load(open(W+'osm.pkl','rb'))
gm=unary_union(polys).buffer(0.01)
LN=[(r'Kelana Jaya','LRT Kelana Jaya Line'),(r'Laluan Ampang','LRT Ampang Line'),(r'Sri Petaling','LRT Sri Petaling Line'),(r'Monorel','KL Monorail'),(r'Laluan Kajang','MRT Kajang Line'),(r'Laluan Putrajaya','MRT Putrajaya Line'),(r'Shah Alam Line','LRT Shah Alam Line'),(r'Laluan Seremban','KTM Komuter Seremban Line'),(r'Port Klang Line','KTM Komuter Port Klang Line'),(r'KLIA Ekspres','KLIA Ekspres'),(r'KLIA Transit','KLIA Transit')]
LINES=[];seen=set()
for rid,t,ws in o['rel']:
    nm=t.get('name') or '';nm2=next((e for p_,e in LN if re.search(p_,nm)),None)
    if not nm2 or (t.get('network') or '') in ('Singapore Rail','Mass Rapid Transit'): continue
    geo=[]
    for w in ws:
        if w in o['railw'] and (nm2,w) not in seen:
            seen.add((nm2,w));cs=o['railw'][w][0]
            if any(gm.contains(Point(x[1],x[0])) for x in cs[::max(1,len(cs)//3)]): geo.append([[x[1],x[0]] for x in cs])
    if geo:
        gg=[[[round(x,4),round(y,4)] for x,y in LineString(q).simplify(0.00015).coords] for q in geo if len(q)>1]
        ex=next((l for l in LINES if l['n']==nm2),None)
        if ex: ex['g']+=gg
        else: LINES.append(dict(n=nm2,c=t.get('colour') or '#555',g=gg))
print('lines',[(l['n'],l['c'],len(l['g'])) for l in LINES])
ST=[];sn=set()
for la,lo_,t in o['st']:
    nm=t.get('name:en') or t.get('name')
    if not nm or t.get('aerialway') or not gm.contains(Point(lo_,la)) or nm in sn: continue
    nm=re.sub(r'^[A-Z]{1,3}\d{2,3}\s+','',nm)
    if not re.match(r'^[A-Za-z0-9 .()\'/&-]+$',nm): continue
    st=t.get('station') or '';net=(t.get('network') or '')+' '+(t.get('operator') or '')
    kind='LRT, MRT or Monorail station' if st in('subway','monorail','light_rail') or re.search('rapid|mrt|lrt|monorail',net,re.I) else 'Railway station'
    sn.add(nm);ST.append([round(la,5),round(lo_,5),re.sub(r'\s+(Station|station|Komuter)$','',nm),kind,1 if kind.startswith('LRT') else 0])
SCH=[]
for typ,i,la,lo_,t in o['sch']:
    nm=t.get('name:en') or t.get('name') or ''
    if not nm or not gm.contains(Point(lo_,la)) or not re.match(r'^[A-Za-z0-9 .,()\'’&/-]+$',nm): continue
    if re.search(r'seminar|theolog|bible college|bible school',nm,re.I): cat=2
    elif re.search(r'methodist|anglo.?chinese|\bacs\b|st\.? mary|wesley|bishop|christian|bukit bintang (boys|girls)',nm,re.I): cat=1
    elif re.search(r'\bst\.? |saint|la ?salle|convent|assunta|holy|sacred heart|our lady|infant jesus|bukit nanas|gabriel|our lady of fatima|good shepherd|maria',nm,re.I) and not re.search(r'stadium|street',nm,re.I): cat=0
    else: continue
    if any(x[2]==nm for x in SCH): continue
    SCH.append([round(la,5),round(lo_,5),nm,cat,'College' if t.get('amenity') in ('college','university') else 'School','',''])
print('stations',len(ST),'schools',collections.Counter(s[3] for s in SCH),[s[2] for s in SCH][:60])
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
