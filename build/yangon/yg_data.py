# Assemble D for yangon/index.html: 655 wards and remainders in 33 townships, measures, churches, railway layer. No Gap Index.
import json,re,collections,duckdb,numpy as np
from shapely import wkt as WKT
from shapely.geometry import shape,Point,mapping
from shapely.ops import unary_union
from shapely.strtree import STRtree
W='/tmp/ygn/work/';R='/tmp/ygn/raw/'
A=json.load(open(W+'areas.json'));CH=json.load(open(W+'churches_in.json'));AC=json.load(open(W+'access.json'));TW=json.load(open(W+'townships.json'))
FAM=[['B','Baptist','#1f63c6'],['C','Catholic','#b23a3a'],['A','Anglican (Church of the Province of Myanmar)','#7d3c98'],['M','Methodist','#0f7c86'],['T','Pentecostal (Assemblies of God and others)','#c2185b'],['E','Other Protestant (Evangelical, Brethren, Churches of Christ)','#d2691e'],['P','Presbyterian and Reformed','#2e7d32'],['L','Lutheran','#a8740c'],['D','Seventh-day Adventist','#5d6d7e'],['O','Armenian Apostolic','#6d4c41']]
FN={k:n for k,n,_ in FAM}
feats=A['features']
polys=[shape(f['geometry']).buffer(0) for f in feats];tree=STRtree(polys)
def where(la,lo):
    p=Point(lo,la)
    for i in tree.query(p):
        if polys[i].contains(p): return feats[i]['properties']
    best=min(range(len(polys)),key=lambda i:polys[i].distance(p))
    return feats[best]['properties'] if polys[best].distance(p)<0.003 else None
def okweb(w):
    w=(w or '').strip()
    if not w or not re.match(r'^(https?://)?[\w.-]+\.[a-z]{2,}',w,re.I) or re.search(r'@|gmail|yahoo|hotmail|outlook\.|blogspot|facebook|fb\.me|instagram|whatsapp|wa\.me|linktr|twitter|x\.com|tiktok|youtube|youtu\.be|vimeo|google\.com|wix|wordpress|wikipedia',w,re.I): return ''
    return w if w.lower().startswith('http') else 'http://'+w
out=[];cnt=collections.Counter();ids=set()
for c in CH:
    a=where(c['la'],c['lo'])
    if not a: continue
    cid=c['ev'].replace('ov:','o').replace(':','')[:24]
    while cid in ids: cid+='x'
    ids.add(cid)
    d=dict(id=cid,n=c['n'],nl=re.sub(r'\s+',' ',c.get('ul','')).strip(),tl=0,g=c['g'],fm=FN[c['g']],dn=c['net'] or '',a='',z='',b=a['town'],nt=a['en'],la=round(c['la'],6),lo=round(c['lo'],6),p='building' if c['ti']=='s' else 'listed',w=okweb(c.get('w')),
           t=FN[c['g']],tb='name',ti=c['ti'],ev='',lt=[c['net']] if c['net'] else [],lb='',sub='',dean='',how=c['how'])
    out.append(d);cnt[a['id']]+=1
print('churches',len(out),collections.Counter(d['ti'] for d in out),collections.Counter(d['g'] for d in out))
Rr=lambda v:None if v is None else round(v,2)
rows={}
for f in feats:
    p=f['properties'];sid=p['id'];ac=AC['1200'].get(sid,{});pop=p['p23'];ok=pop>=500;p['res']=ok;km=p['km2']
    m=dict(pop=[round(pop),None,ok],dens=[Rr(pop/km),None,ok],grow=[Rr(100*(p['wp25']-p['wp20'])/p['wp20']) if p['wp20']>200 else None,None,ok],
           ch=[Rr(1e4*cnt.get(sid,0)/pop) if pop>0 else None,None,ok],ppc=[Rr(ac.get('ppc')) if ac.get('ppc') else None,None,ok],beyond=[Rr(ac.get('beyond')),None,ok],dist=[round(ac['dist']) if ac.get('dist') is not None else None,None,ok])
    rows[sid]=m
NF=[]
for f,g0 in zip(feats,polys):
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(mapping(g0.simplify(0.00008,preserve_topology=True))),parse_float=lambda x:round(float(x),5))
    NF.append(dict(type='Feature',properties=dict(id=sid,n=p['en'],na=p['my'] if not p.get('rest') else '',b=p['town'],r=p['dist'],res=p['res'],km2=round(p['km2'],2),m=rows[sid]),geometry=g))
BO=[];by=collections.defaultdict(list)
for f,g in zip(feats,polys): by[f['properties']['town']].append(g)
for l,gs in sorted(by.items()):
    u=unary_union([x.buffer(0.0003) for x in gs]).buffer(-0.0003).simplify(0.0004);c=u.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=l,na=TW[l]['my'],c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda x:round(float(x),5))))
gm=unary_union(polys).buffer(0.01)
gg=[]
for cl,w in duckdb.connect().execute("select class,wkt from '"+R+"rail.parquet' where class='standard_gauge'").fetchall():
    g=WKT.loads(w)
    if not g.intersects(gm): continue
    g=g.intersection(gm)
    for q in (getattr(g,'geoms',None) or [g]):
        if q.geom_type=='LineString' and len(q.coords)>1: gg.append([[round(x,4),round(y,4)] for x,y in q.simplify(0.00008).coords])
LINES=[dict(n='Railway lines (Myanma Railways, incl. the Yangon Circular Railway)',c='#555',g=gg)]
ST=[];sn=set()
for n,la,lo in duckdb.connect().execute("select name,la,lo from '"+R+"stations.parquet'").fetchall():
    if not n or re.search('[\u1000-\u109f]',n) or re.search('power|bus|fire|police|gas|petrol|fuel',n,re.I) or not gm.contains(Point(lo,la)): continue
    nm=re.sub(r'\s+(Railway Station|Train Station|Station)$','',n).strip()
    if nm.lower() in sn or any(abs(s[0]-la)<0.002 and abs(s[1]-lo)<0.002 for s in ST): continue
    sn.add(nm.lower());ST.append([round(la,5),round(lo,5),nm,'Railway station',0])
print('lines',len(gg),'stations',len(ST))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=out,lay=dict(lines=LINES,st=ST,hs=[],sch=[]),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'),'pop',sum(f['properties']['m']['pop'][0] for f in NF))
