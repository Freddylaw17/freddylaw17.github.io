from jlm_names import CN,AN,QNM,HN
# Assemble D for jerusalem/index.html: CBS 2022 census units + measures, churches, layers. No Gap Index for Jerusalem (see About).
import json,pickle,re,collections,numpy as np
from shapely.geometry import shape,Point,LineString,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/jlm/work/'
A=json.load(open(W+'areas.json'));CH=json.load(open(W+'churches.json'));AC=json.load(open(W+'access.json'))
FAM=json.load(open(W+'fam.json'))
FN={k:n for k,n,_ in FAM}
feats=A['features']
for f in feats:
    p=f['properties'];p['lga']=p['q'];p['wn']=p['en']
    p['ward']=p['wn']
polys=[shape(f['geometry']).buffer(0) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    best=min(range(len(polys)),key=lambda i:polys[i].distance(p))
    return feats[best]['properties'] if polys[best].distance(p)<0.003 else None
out=[];cnt=collections.Counter();ids=set()
def okweb(w):
    w=(w or '').strip()
    if not w or not re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',w,re.I) or re.search(r'@|gmail|yahoo|hotmail|outlook\.|blogspot|facebook|instagram|whatsapp|wa\.me|linktr|twitter|x\.com|tiktok|youtube',w,re.I): return ''
    return w if w.lower().startswith('http') else 'http://'+w
FLAT=re.compile(r'\b(flat|floor|room|apartment|apt|suite|house no|h\.? ?no)\b',re.I) if True else re.compile(r'\b(flat|floor|room|apartment|apt|suite|block [a-z0-9]+ flat|house \d+[a-z]?,? .*estate)\b',re.I)
PH=re.compile(r'(\+?20|\b0)1[0125][\s-]?\d{3,4}[\s-]?\d{4}|\b0?2[\s-]?\d{4}[\s-]?\d{4}|[٠-٩]{7,}')
KIND={'c':'Local congregation','h':'Holy site or pilgrimage church','m':'Monastery, convent or religious house'}
for c in CH:
    a=where(c['la'],c['lo'])
    if not a: continue
    cid=c['ev'].replace('ov:','o').replace(':','')[:24]
    cid=re.sub(r'[^A-Za-z0-9]','',cid) or 'c'
    while cid in ids: cid+='x'
    ids.add(cid)
    d=dict(id=cid,n=c['n'],nl=CN[c['n']][0],nh=CN[c['n']][1],tl=0,g=c['g'],fm=FN[c['g']],dn=c['net'] or '',k=c['k'],kn=KIND[c['k']],a='',z='',b=a['lga'],nt=a['wn'],la=round(c['la'],6),lo=round(c['lo'],6),p=c['p'],w=okweb(c.get('w')),
           t=FN[c['g']],tb='name',ti=c['ti'],src=c['src'],ev='',lt=[c['net']] if c['net'] else [],lb='',sub='',dean='')
    out.append(d);cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['ti'] for d in out),collections.Counter(d['p'] for d in out))
R=lambda v:None if v is None else round(v,2)
rows={}
for f in feats:
    p=f['properties'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=p['p22'];ok=pop>=1000;p['res']=ok
    km=p['km2']
    m=dict(pop=[round(pop),None,ok],dens=[R(pop/km),None,ok],grow=[R(100*(p['w25']-p['w20'])/p['w20']) if p['w20']>200 else None,None,ok],
           wage=[p['wage'],None,ok],nocar=[p['nocar'],None,ok],deg=[p['deg'],None,ok],young=[p['young'],None,ok],
           ch=[R(1e4*cnt.get(sid,0)/pop) if pop>0 else None,None,ok],ppc=[R(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[R(ac.get('beyond')),None,ok],dist=[round(ac['dist']) if ac.get('dist') is not None else None,None,ok])
    rows[sid]=m
NF=[]
for f,g0 in zip(feats,polys):
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(mapping(g0.simplify(0.0002,preserve_topology=True))),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['wn'],na=p['ar'] or (lambda m:(AN.get(m.group(1),m.group(1))+(' (منطقة '+m.group(2)+')' if m.group(2) else '')))(re.match(r'^(.*?)(?: \(area (\d+)\))?$',p['wn'])),nh=re.sub(r'[A-Za-z][A-Za-z\' ]*[A-Za-z]',lambda m:HN.get(m.group(0),m.group(0)),p['he']),sa=p['sa'],b=p['lga'],qh=QNM[int(re.match(r'Quarter (\d+)',p['lga']).group(1))][0],qa=QNM[int(re.match(r'Quarter (\d+)',p['lga']).group(1))][1],r='Jerusalem',rel=p['rel'],relig=p['relig'],res=p['res'],km2=round(p['km2'],2),m=rows[sid])
    NF.append(dict(type='Feature',properties=pr,geometry=g))
BO=[]
by=collections.defaultdict(list)
for f,g in zip(feats,polys): by[f['properties']['lga']].append(g)
for l,gs in sorted(by.items()):
    u=unary_union([x.buffer(0.0003) for x in gs]).buffer(-0.0003).simplify(0.0004)
    c=u.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=l,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda x:round(float(x),5))))
# ---- layers
o=pickle.load(open(W+'osm.pkl','rb'))
gm=unary_union(polys).buffer(0.004)
LINES=[];seen=set()
def lname(t):
    nm=t.get('name:en') or t.get('name') or ''
    if t.get('route')=='light_rail' and 'Jerusalem' in nm and 'Red' in nm: return 'Light rail Red Line','#d7261e'
    if t.get('route')=='light_rail' and 'Jerusalem' in nm and 'Green' in nm: return 'Light rail Green Line','#2e8b57'
    if t.get('route')=='light_rail' and 'Jerusalem' in nm and 'Yellow' in nm: return 'Light rail Yellow Line (under construction or partial)','#e0a100'
    if t.get('route')=='train' and ('Jerusalem' in nm or 'Malha' in nm): return 'Israel Railways','#555'
    return None,None
for rid,t,ws in o['rel']:
    nm2,col=lname(t)
    if not nm2: continue
    geo=[]
    for w in ws:
        if w in o['railw'] and w not in seen:
            seen.add(w);cs=o['railw'][w][0]
            if any(gm.contains(Point(x[1],x[0])) for x in cs[::max(1,len(cs)//3)]): geo.append([[x[1],x[0]] for x in cs])
    if geo:
        gg=[[[round(x,4),round(y,4)] for x,y in LineString(q).simplify(0.00008).coords] for q in geo if len(q)>1]
        ex=next((l for l in LINES if l['n']==nm2),None)
        if ex: ex['g']+=gg
        else: LINES.append(dict(n=nm2,c=col,g=gg))
print('lines',[(l['n'],len(l['g'])) for l in LINES])
ST=[];sn=set()
for la,lo,t in o['st']:
    nm=t.get('name:en') or t.get('name')
    if not nm or not gm.contains(Point(lo,la)) or nm in sn or t.get('railway')!='station': continue
    sn.add(nm);ST.append([round(la,5),round(lo,5),nm,'Railway station',0])
SCH=[]
for typ,i_,la,lo,t in o['sch']:
    nm=t.get('name:en') or t.get('name') or ''
    if not nm or not gm.contains(Point(lo,la)): continue
    nmx=nm+' '+(t.get('name') or '')
    if re.search(r'seminary|theolog|ecole biblique|école biblique|studium|bible college|jerusalem university college',nmx,re.I): cat=3
    elif re.search(r'fr[eè]res|terra sancta|tera santa|rosary|schmidt|sion|saint joseph|st\.? joseph|salesian|latin patriarch|البطريركية اللاتينية|الفرير|تراسنطا|الوردية|شميدت|catholic|كاثوليك|اللاتين',nmx,re.I): cat=0
    elif re.search(r"anglican|st\.? george'?s school|bishop gobat|lutheran|evangelical|إنجيلي|انجيلي|اللوثرية|المطران|redeemer|helen keller|talitha",nmx,re.I): cat=1
    elif re.search(r'orthodox|أرثوذكس|ارثوذكس|armenian|ارمن|أرمن|syriac|سريان',nmx,re.I): cat=2
    else: continue
    if not re.match(r'^[A-Za-z0-9 .,()\'’&/\-éèàçœ]+$',nm): nm=t.get('name:en') or ''
    if not nm or any(x[2]==nm for x in SCH): continue
    SCH.append([round(la,5),round(lo,5),nm,cat,'College' if t.get('amenity') in ('college','university') else 'School','',''])
print('stations',len(ST),'schools',collections.Counter(s[3] for s in SCH))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=0),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
