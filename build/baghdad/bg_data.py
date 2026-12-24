# Assemble D for baghdad/index.html: mahallas + measures, churches, railway layer. No wealth layer (no open small-area wealth data for Iraq), no Gap Index.
import json,re,collections
from shapely.geometry import shape,Point,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/bg/work/';R='/tmp/bg/raw/'
A=json.load(open(W+'areas.json'));CH=json.load(open(W+'churches.json'));AC=json.load(open(W+'access.json'))
FAM=[['C','Chaldean Catholic','#b23a3a'],['K','Syriac Catholic','#d2691e'],['L','Latin, Armenian Catholic and Melkite Catholic','#c2185b'],['E','Assyrian Church of the East and Ancient Church of the East','#7d3c98'],['O','Syriac Orthodox','#1f63c6'],['R','Armenian, Greek and Coptic Orthodox','#0f7c86'],['P','Protestant and Anglican','#a8740c'],['D','Seventh-day Adventist','#5d6d7e'],['I','Denomination not found','#9aa0aa']]
FN={k:n for k,n,_ in FAM}
feats=A['features']
for f in feats:
    p=f['properties'];p['lga']=p['dist'];p['gov']=p['dist']
    p['wn']=p['en']+(' · '+p['q'] if p['q'] and p['kind']=='m' else '')
polys=[shape(f['geometry']).buffer(0) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    best=min(range(len(polys)),key=lambda i:polys[i].distance(p))
    return feats[best]['properties'] if polys[best].distance(p)<0.003 else None
out=[];cnt=collections.Counter();ids=set()
for c in CH:
    a=where(c['la'],c['lo'])
    if not a: print('OUTSIDE',c['n']);continue
    cid=c['ev'].replace('ov:','o').replace(':','')[:24]
    while cid in ids: cid+='x'
    ids.add(cid)
    out.append(dict(id=cid,n=c['n'],nl=re.sub(r'\s+',' ',c.get('ul','')).strip(),tl=0,g=c['g'],fm=FN[c['g']],dn=c['net'] or '',a='',z='',b=a['lga'],nt=a['wn'],la=round(c['la'],6),lo=round(c['lo'],6),p='building' if c['ti']=='s' else 'listed',w='',
           t=FN[c['g']],tb='name',ti=c['ti'],ev='',lt=[c['net']] if c['net'] else [],lb='',sub='',dean='',how=c['how']))
    cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['ti'] for d in out))
Rd=lambda v:None if v is None else round(v,2)
NF=[]
for f,g0 in zip(feats,polys):
    p=f['properties'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=p['p25'];ok=pop>=1000;km=p['km2']
    m=dict(pop=[round(pop),None,ok],dens=[Rd(pop/km),None,ok],grow=[Rd(100*(p['p25']-p['p20'])/p['p20']) if p['p20']>200 else None,None,ok],
           ch=[Rd(1e4*cnt.get(sid,0)/pop) if pop>0 else None,None,ok],ppc=[Rd(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[Rd(ac.get('beyond')),None,ok],dist=[round(ac['dist']) if ac.get('dist') is not None else None,None,ok])
    g=json.loads(json.dumps(mapping(g0.simplify(0.00015,preserve_topology=True))),parse_float=lambda x:round(float(x),5))
    NF.append(dict(type='Feature',properties=dict(id=sid,n=p['wn'],na=(p['ar']+(' · '+p['qar'] if p['qar'] and p['kind']=='m' else '')),b=p['lga'],r=p['gov'],res=ok,km2=round(km,2),m=m),geometry=g))
BO=[];by=collections.defaultdict(list)
for f,g in zip(feats,polys): by[f['properties']['lga']].append(g)
for l,gs in sorted(by.items()):
    u=unary_union([x.buffer(0.0003) for x in gs]).buffer(-0.0003).simplify(0.0004);c=u.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=l,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda x:round(float(x),5))))
gm=unary_union(polys).buffer(0.01)
gg=[]
rl=json.load(open(R+'bgrail/bgrail.geojson'))['features']
for f in rl:
    if f['geometry']['type']!='LineString' or f['properties']['tags'].get('railway')!='rail': continue
    g=shape(f['geometry'])
    if not g.intersects(gm): continue
    g=g.intersection(gm)
    for q in (getattr(g,'geoms',None) or [g]):
        if q.geom_type=='LineString' and len(q.coords)>1: gg.append([[round(x,4),round(y,4)] for x,y in q.simplify(0.00008).coords])
LINES=[dict(n='Railway lines (Iraqi Republic Railways)',c='#555',g=gg)]
ST=[]
for f in rl:
    t=f['properties']['tags']
    if t.get('railway')!='station': continue
    c=shape(f['geometry']).representative_point()
    if not gm.contains(c): continue
    nm=re.sub(r'\s+(Railway Station|Train Station|Station)$','',t.get('name:en') or '').strip()
    if nm: ST.append([round(c.y,5),round(c.x,5),nm,'Railway station',0])
print('lines',len(gg),'stations',ST)
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=[]),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'))
