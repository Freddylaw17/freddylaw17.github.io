# Assemble D for algiers/index.html in the Doha/Dubai template format: 57 communes with measures and a two-part
# distance gap (residents, road km to the nearest church), the churches, Metro/tram/rail layers.
import json,pickle,re,numpy as np
from shapely.geometry import mapping,Point,LineString
from shapely.ops import unary_union
F=pickle.load(open('/tmp/cas/work/areas.pkl','rb'));AC=json.load(open('/tmp/cas/work/access.json'));CH=json.load(open('/tmp/cas/work/churches.json'))
d=pickle.load(open('/tmp/cas/work/osmgeo.pkl','rb'))
def r1(v,k=2): return None if v is None else round(v,k)
chpt=[(c['n'],c['la'],c['lo']) for c in CH['cong']]
for x in F:
    a=AC['area'][x['id']];p=x['c24'];x['res']=p>=1000
    x['M']=dict(pop=p,dens=p/x['km2'],chg15=100*(x['c24']-x['c14'])/x['c14'] if x['c14']>=1000 else None,chg20=a['far3'] if a else None,men=x['rwi'],
                road=a['road'] if a else None,line=a['line'] if a else None,metro=a['metro'] if a else None)
    pc=a['pc'] if a else [x['g'].representative_point().y,x['g'].representative_point().x];x['pc']=pc
    x['site']=min(chpt,key=lambda c:np.hypot((c[1]-pc[0])*111320,(c[2]-pc[1])*92700))[0]
E=[x for x in F if x['res'] and x['M']['road'] is not None]
def prank(vals):
    v=np.array(vals,float);o=v.argsort().argsort().astype(float)
    for val in set(v.tolist()):
        idx=np.where(v==val)[0]
        if len(idx)>1:o[idx]=o[idx].mean()
    return 100*o/(len(v)-1)
road=[x['M']['road'] for x in E];line=[x['M']['line'] for x in E];pop=[x['c24'] for x in E];p20=[x['c14'] for x in E]
dens=[x['M']['dens'] for x in E];gro=[x['M']['chg15'] or 0 for x in E]
P_road,P_pop=prank(road),prank(pop);score=lambda ps:np.mean(np.array(ps),axis=0)
main=score([P_road,P_pop])
V={'Straight-line distance instead of road distance':score([prank(line),P_pop]),
   'Residents in 2014 instead of 2024 (census)':score([P_road,prank(p20)]),
   'Add growth 2014–2024 as a third part':score([P_road,P_pop,prank(gro)]),
   'Residents per km² instead of residents':score([P_road,prank(dens)])}
def ranks(s): o=(-s).argsort();r=np.empty(len(s),int);r[o]=np.arange(1,len(s)+1);return r
RM=ranks(main);N=len(E);K=max(1,round(N*0.15))
def spear(a,b): return float(np.corrcoef(ranks(a),ranks(b))[0,1])
sens={k:[round(spear(main,v),3),int(len(set(np.where(ranks(v)<=K)[0])&set(np.where(RM<=K)[0])))] for k,v in V.items()}
allr=[RM]+[ranks(v) for v in V.values()];top5=max(1,round(N*0.2))
for i,x in enumerate(E):
    rr=[int(r[i]) for r in allr];x['gr']=[int(RM[i]),min(rr),max(rr),[int(round(P_road[i])),int(round(P_pop[i]))]]
    x['M']['gap']=float(main[i]);x['cc']='l' if all(r<=top5 for r in rr) else ''
fs=[];dag={}
for x in F:
    m={k:[r1(v,3 if k in('road','line','metro') else 2),None,bool(x['res']) and v is not None] for k,v in x['M'].items()}
    m.setdefault('gap',[None,None,False])
    g=x['g'].simplify(0.0001,preserve_topology=True)
    fs.append(dict(type='Feature',properties=dict(id=x['id'],n=x['n'],ar=x['ar'],code=x['code'],b=x['da'],res=bool(x['res']),m=m,cc=x.get('cc',''),gr=x.get('gr'),site=x['site'],
        p20=round(x['c14']),p25=round(x['c24']),p04=x['c04'],pref=x['pref'],pc=[round(x['pc'][0],5),round(x['pc'][1],5)],km2=round(x['km2'],2)),
        geometry=json.loads(json.dumps(mapping(g)),parse_float=lambda s:round(float(s),5))))
    dag.setdefault(x['da'],[]).append(x['g'])
boro=[]
for s,gs in sorted(dag.items()):
    u=unary_union([g.buffer(0.0003) for g in gs]).buffer(-0.0003).simplify(0.0003);c=u.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=s,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda s:round(float(s),5))))
polys=[(x['g'],x) for x in F];FN={k:n for k,n,_ in CH['fam']}
cong=[]
for c in CH['cong']:
    x=next(x for g,x in polys if g.contains(Point(c['lo'],c['la'])))
    cong.append(dict(id=c['id'],n=c['n'],g=c['g'],fm=FN[c['g']],dn=c['t'],t=c['t'],tb='directory',a='',z='',b=x['da'],nt=x['n'],la=c['la'],lo=c['lo'],p='building',w=c['w'],ti='d',ev='',lt=[],src=c['src'],note=c['note'],host='',site=''))
    print(c['id'],x['n'],x['da'])
WIL=unary_union([x['g'] for x in F]).buffer(0.01)
COL={'subway':'#c8102e','tram':'#0f7c86','rail':'#555'};NM={'subway':'Metro','tram':'Casablanca tramway','rail':'Railway lines (ONCF, Al Bidaoui)'}
LINES=[]
for r in ('tram','rail'):
    gg=[]
    for l in d['lines']:
        if l['r']!=r or len(l['c'])<2: continue
        ls=LineString(l['c'])
        if not ls.intersects(WIL): continue
        gg.append([[round(a,5),round(b,5)] for a,b in ls.simplify(0.00005).coords])
    LINES.append(dict(n=NM[r],c=COL[r],g=gg))
ST=[];seen=set()
for s in d['st']:
    t=s['t'];nm=t.get('name:fr') or t.get('name') or ''
    if not nm or not WIL.contains(Point(s['lo'],s['la'])): continue
    kind='Tram' if (t.get('railway')=='tram_stop' or t.get('tram')=='yes') else 'Railway' if t.get('railway') in ('station','halt') or t.get('train')=='yes' else None
    if not kind: continue
    nm=re.sub(r'^Station (de Métro )?','',nm).strip()
    k=(nm,kind)
    if k in seen: continue
    seen.add(k);ST.append([round(s['la'],5),round(s['lo'],5),nm,kind,1 if kind=='Tram' else 0])
print('lines',[(l['n'],len(l['g'])) for l in LINES],'stations',len(ST))
D=dict(nta=dict(type='FeatureCollection',features=fs),boro=boro,fam=CH['fam'],cong=cong,lay=dict(lines=LINES,st=ST,hs=[],sch=[]),gap=dict(n=N,k=K,sens=sens,drop={}),sites={},summ=AC['summ'],left=CH['left'])
json.dump(D,open('/tmp/cas/work/D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D',os.path.getsize('/tmp/cas/work/D.json'),'ranked',N,sens)
for x in sorted(E,key=lambda x:x['gr'][0])[:10]: print(x['gr'][:3],x['n'],round(x['c24']),round(x['M']['road'],1),x['cc'])
print('robust',[x['n'] for x in E if x.get('cc')=='l'])
print('nonres',[x['n'] for x in F if not x['res']])
