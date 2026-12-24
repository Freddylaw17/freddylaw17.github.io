# Assemble D for bangkok/index.html: 169 khwaeng + measures, churches, layers, two-part Church Presence Gap Index.
import json,pickle,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='work/'
A=json.load(open(W+'areas.json'));AD2=json.load(open(W+'bkk_adm2.geojson'))['features']
CH,FAM=pickle.load(open(W+'classed.pkl','rb'));AC=json.load(open(W+'access.json'));K=AC['K'];AC=AC['acc']
feats=A['features'];polys=[shape(f['geometry']) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return i
    best=min(range(len(polys)),key=lambda i:polys[i].distance(p));return best if polys[best].distance(p)<0.003 else None
RES=r'หมู่บ้าน|village|mansion|แมนชั่น|mu ?ban|moo ?ban|คอนโด|condo|apartment|อพาร์ท'
OFFICE=r'ห้องประชุม|อาคาร|ตึก|tower|hotel|โรงแรม|plaza|พลาซ่า|mall'
FN={k:n for k,n,_ in FAM}
out=[];cnt=collections.Counter();ids=set();hid=0
def site(w):
    if not w or re.search(r'goo\.gl|g\.co/|hotmail|gmail|yahoo|outlook|line\.me|linktr',w,re.I): return ''
    return w if w.lower().startswith('http') else 'http://'+w
for c in CH:
    i=where(c['la'],c['lo'])
    if i is None: continue
    pr=feats[i]['properties'];a=(c.get('a') or '').strip().strip('"')
    p='building' if 'osm' in c['srcs'] else 'listing';la,lo=c['la'],c['lo']
    if c['g']!='C' and re.search(RES,a,re.I) and not re.search(OFFICE,a,re.I):
        rp=polys[i].representative_point();la,lo=rp.y,rp.x;p='area';a='';hid+=1
    a=re.sub(r'\s*,?\s*(แขวง|เขต|กรุงเทพ|Bangkok|กทม).*$','',a).strip(' ,')
    if re.search(r'\b0[689]\d{7,8}\b|\+66|@',a): a=''
    cid=re.sub(r'[^0-9a-z]','',c['id'].lower())[:12]
    while cid in ids: cid+='x'
    ids.add(cid)
    nm=c['n'].strip().strip('"');en=c['com'].get('en') or ''
    d=dict(id=cid,n=nm,ne=en if en and en!=nm else '',g=c['g'],fm=FN[c['g']],dn=c['net'],a=a,z='',b=pr['b'],nt=pr['n'],la=round(la,6),lo=round(lo,6),p=p,w=site(c.get('w')),
           t='Catholic' if c['g']=='C' else 'Orthodox' if c['g']=='O' else 'Protestant',tb=c['basis'],ti='s' if c['srcs']=={'osm'} else 'd',ev='osm' if 'osm' in c['srcs'] else '',lt=[c['net']] if c['net'] else [],lb={'name':'Read from the church\u2019s name','website':'From the church\u2019s own website','listing':'From the church\u2019s own place listing category','':''}[c['basis']],sub=pr['n'] if p=='area' else '')
    out.append(d);cnt[pr['id']]+=1
print('churches',len(out),'hidden homes',hid,collections.Counter(d['ti'] for d in out),collections.Counter(d['p'] for d in out))
Rd=lambda v:None if v is None else round(v,2)
rows={};POP={}
for f in feats:
    p=f['properties'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=p['p25']*K;POP[sid]=pop;ok=pop>=1000;p['res']=ok
    m=dict(pop=[round(pop),None,ok],dens=[Rd(pop/p['km2']),None,ok],chg=[Rd(100*(p['p25']/p['p15']-1)) if p['p15'] else None,None,ok],chg30=[Rd(100*(p['p30']/p['p25']-1)) if p['p25'] else None,None,ok],
           ch=[Rd(1e4*cnt.get(sid,0)/pop) if pop else None,None,ok],ppc=[Rd(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[Rd(ac.get('beyond')),None,ok])
    rows[sid]=m
E_=[f['properties']['id'] for f in feats if f['properties']['res']]
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',grow='chg'):
    ac=AC[acckey];MAXP=max(ac[s]['ppc'] for s in E_ if ac.get(s,{}).get('ppc'))
    pp=[ac[s]['ppc'] if ac.get(s,{}).get('ppc') else MAXP*1.5 for s in E_]
    return np.vstack([pct(pp),pct([rows[s][grow][0] for s in E_])]).T
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261222);Wt=rng.dirichlet([1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt])
lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15);sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600')),('Growth 2025–2030 (projected) instead of 2015–2025',dict(grow='chg30'))]:
    g2=comps(**kw).mean(1);sens[name]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
drop={}
for i in range(2):
    g2=C[:,1-i];drop['Only '+('growth' if i==0 else 'residents per church')]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CC={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True]
    GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]];CC[s]='l' if hi[i]<=top5 else ''
print('ranked',N,'robust',sum(1 for v in CC.values() if v),sens,drop)
NF=[]
for f in feats:
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(shape(f['geometry']).simplify(0.0001).__geo_interface__),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['n'],nth=p['nth'],b=p['b'],r=p['bth'],res=p['res'],km2=round(p['km2'],2),m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
BO=[]
for f in AD2:
    p=f['properties'];g=json.loads(json.dumps(shape(f['geometry']).simplify(0.0002).__geo_interface__),parse_float=lambda x:round(float(x),5))
    c=shape(f['geometry']).representative_point()
    BO.append(dict(type='Feature',properties=dict(n=p['adm2_name'],nth=p['adm2_name1'],c=[round(c.y,4),round(c.x,4)]),geometry=g))
# ---- layers
o=pickle.load(open(W+'osm.pkl','rb'))
gm=unary_union(polys).buffer(0.005)
LINES=[];seen=set()
NAMES={'BTS':'BTS Skytrain'}
for rid,t,ws in o['rel']:
    if t.get('route') not in ('train','subway','monorail','light_rail'): continue
    nm=t.get('name:en') or t.get('name') or '';ref=t.get('ref') or ''
    if t.get('route')=='train' and not re.search(r'red|airport|SRT Dark Red|SRT Light Red|ARL|City Line',nm+' '+ref+' '+(t.get('network') or ''),re.I): continue
    nm2=re.sub(r'\s*:.*$','',re.sub(r'\s*\(.*?\)','',nm)).strip() or ref
    nm2=re.sub(r'\s*(→|->|=>).*$','',nm2)
    geo=[]
    for w in ws:
        if w in o['railw'] and w not in seen:
            seen.add(w);cs=o['railw'][w][0]
            if any(gm.contains(Point(x[1],x[0])) for x in cs[::max(1,len(cs)//3)]): geo.append([[x[1],x[0]] for x in cs])
    if geo:
        gg=[[[round(x,4),round(y,4)] for x,y in LineString(q).simplify(0.00015).coords] for q in geo if len(q)>1]
        col=t.get('colour') or '#555'
        ex=next((l for l in LINES if l['n']==nm2),None)
        if ex: ex['g']+=gg
        else: LINES.append(dict(n=nm2,c=col,g=gg))
print('lines',[(l['n'],l['c'],len(l['g'])) for l in LINES])
ST=[];sn=set()
for la,lo_,t in o['st']:
    nm=t.get('name:en') or t.get('name')
    if not nm or not gm.contains(Point(lo_,la)) or nm in sn or not re.match(r"^[A-Za-z0-9 .()'/&-]+$",nm): continue
    net=(t.get('network') or '')+' '+(t.get('operator') or '')+' '+(t.get('station') or '')
    kind='Rail transit station' if re.search(r'BTS|MRT|subway|light_rail|monorail|Airport Rail|SRT Red|Red Line',net,re.I) or t.get('station') in ('subway','light_rail','monorail') else 'Railway station'
    sn.add(nm);ST.append([round(la,5),round(lo_,5),re.sub(r'\s+(Station|station)$','',nm),kind,1 if kind.startswith('Rail transit') else 0])
SCH=[]
for typ,i,la,lo_,t in o['sch']:
    nm=t.get('name:en') or t.get('name') or ''
    if not nm or not gm.contains(Point(lo_,la)): continue
    nmall=nm+' '+(t.get('name') or '')
    if re.search(r'seminary|theolog|bible college|ศาสนศาสตร์|สามเณราลัย|พระคริสตธรรม',nmall,re.I): cat=3
    elif re.search(r'assumption|อัสสัมชัญ|st\.? |saint|เซนต์|เซ็นต์|มาแตร์|mater dei|เซนต์คาเบรียล|gabriel|don bosco|ดอนบอสโก|ดรุณาราม|ซางตาครู้ส|santa cruz|เซนต์โยเซฟ|joseph|เซนต์ฟรังซิส|francis|มารีวิทย์|marie|ราชินีมารี|holy|sacred heart|คาทอลิก|catholic|ฟาติมา|fatima|lourdes|ลูร์ด|นักบุญ|แม่พระ|ซาเลเซียน|เซนต์หลุยส์|louis|มงฟอร์ต|montfort|อัสสัมชัญ|ดาราสมุทร|stella maris|ปิยะมหาราชาลัย|seton|เซนต์ดอมินิก|dominic|กาญจนาภิเษกวิทยาลัย xx',nmall,re.I) and not re.search(r'buddh|พุทธ|วัด(?!นักบุญ)',nmall,re.I): cat=0
    elif re.search(r'christian|คริสเตียน|วัฒนาวิทยาลัย|wattana wittaya|bangkok christian|กรุงเทพคริสเตียน|ประชาธิปัตย์ xx|มหาวิทยาลัยคริสเตียน|เวสลีย์|methodist|baptist|adventist|มิชชั่น|mission|ekamai international|เอกมัย อินเตอร์|ICS|international christian',nmall,re.I): cat=1
    else: continue
    if any(x[2]==nm for x in SCH): continue
    SCH.append([round(la,5),round(lo_,5),nm,cat,'College' if t.get('amenity') in ('college','university') else 'School','',''])
print('stations',len(ST),'schools',collections.Counter(s[3] for s in SCH))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'),'pop',round(sum(POP.values())))
