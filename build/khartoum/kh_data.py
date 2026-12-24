# Assemble D for khartoum/index.html: 614 hexagon areas in 7 localities, 21 churches, rail layer. No Gap Index, no wealth (Meta RWI has no Sudan file).
import json,re,collections
from shapely.geometry import shape,Point,LineString,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/khr/work/';R='/tmp/khr/raw/'
A=json.load(open(W+'areas.json'));CH=json.load(open(W+'churches.json'));AC=json.load(open(W+'access.json'));FAM=json.load(open(W+'fam.json'))
FN={k:n for k,n,_ in FAM}
feats=A['features']
polys=[shape(f['geometry']).buffer(0) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    best=min(range(len(polys)),key=lambda i:polys[i].distance(p))
    return feats[best]['properties'] if polys[best].distance(p)<0.003 else None
out=[];cnt=collections.Counter()
for i,c in enumerate(CH):
    a=where(c['la'],c['lo']);assert a,c['n']
    d=dict(id='c%02d'%(i+1),n=c['n'],nl=c['nl'],tl=0,g=c['g'],fm=FN[c['g']],dn=c['net'],a='',z='',b=a['loc'],nt=a['name'],la=c['la'],lo=c['lo'],p=c['p'],w='',
           t=FN[c['g']],tb='name',ti=c['ti'],ev=c['ev'],lt=[c['net']] if c['net'] else [],lb='',sub='',dean='',how=c['how'])
    out.append(d);cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['b'] for d in out))
Rn=lambda v:None if v is None else round(v,2)
NF=[]
for f,g0 in zip(feats,polys):
    p=f['properties'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=p['p25'];ok=pop>=1000 and p['kind']=='hex';km=p['km2']
    m=dict(pop=[round(pop),None,ok],dens=[Rn(pop/km) if km>0 else None,None,ok],ch=[Rn(1e4*cnt.get(sid,0)/pop) if pop>0 else None,None,ok],
           ppc=[Rn(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[Rn(ac.get('beyond')),None,ok],dist=[round(ac['dist']) if ac.get('dist') is not None else None,None,ok])
    g=json.loads(json.dumps(mapping(g0.simplify(0.0002,preserve_topology=True))),parse_float=lambda x:round(float(x),5))
    nm=p['name']+(' · '+p['hint'] if p['hint'] else '')
    NF.append(dict(type='Feature',properties=dict(id=sid,n=nm,na=p['ar'],b=p['loc'],r='Khartoum State',res=ok,km2=round(km,2),m=m,kind=p['kind']),geometry=g))
for f in NF:
    for d in out:
        if d['nt']==[x for x in feats if x['properties']['id']==f['properties']['id']][0]['properties']['name']: d['nt']=f['properties']['n']
BO=[];by=collections.defaultdict(list)
for f,g in zip(feats,polys): by[f['properties']['loc']].append(g)
for l,gs in sorted(by.items()):
    u=unary_union([x.buffer(0.0003) for x in gs]).buffer(-0.0003).simplify(0.001)
    c=u.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=l,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda x:round(float(x),5))))
O=json.load(open(R+'osm.json'))
gm=unary_union(polys).buffer(0.005)
gg=[]
for r in O['rail']:
    if r['t'].get('service') in ('siding','yard','spur') or r['t'].get('usage')=='industrial': continue
    ls=LineString(r['g'])
    if not ls.intersects(gm): continue
    q=ls.intersection(gm)
    for x in (getattr(q,'geoms',None) or [q]):
        if x.geom_type=='LineString' and len(x.coords)>1: gg.append([[round(a,4),round(b,4)] for a,b in x.simplify(0.0001).coords])
LINES=[dict(n='Railway lines (Sudan Railways)',c='#555',g=gg)]
ST=[];sn=set()
for s in O['st']:
    nm=s['t'].get('name:en') or ''
    if not nm and re.match(r'^[A-Za-z]',s['t'].get('name','')): nm=s['t']['name']
    nm=re.sub(r'\s*\(.*\)$','',re.sub(r'\s+(Train Station|train station|Station|station)$','',nm)).strip()
    if not nm or 'Metro' in nm: continue
    nm=nm[0].upper()+nm[1:]
    if nm.lower() in sn or not gm.contains(Point(s['lo'],s['la'])): continue
    sn.add(nm.lower());ST.append([round(s['la'],5),round(s['lo'],5),nm,'Railway station',0])
SCH=[]
for s in O['sch']:
    t=s['t'];nm=t.get('name:en') or t.get('name','')
    M={'Comboni College Khartoum (Secondary School)':("Comboni College, Khartoum",0),"Sister's School":("Sisters' School (St Joseph's), Khartoum",0),
       'مدرسة كلية السلام الإنجيلية':("Evangelical Peace College school",1),'مدرسة بحري الإنجيلية':("Bahri Evangelical School",1)}
    if nm in M and not any(x[2]==M[nm][0] for x in SCH): SCH.append([round(s['la'],5),round(s['lo'],5),M[nm][0],M[nm][1],'School','',''])
print('lines',len(gg),'stations',ST,'schools',len(SCH))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'),'areas',len(NF),'ranked-res',sum(1 for f in NF if f['properties']['res']))
for d in out: print(d['id'],d['n'],'|',d['b'],'|',d['nt'])
