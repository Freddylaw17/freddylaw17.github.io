import json,pickle,math,re,numpy as np
from shapely.geometry import mapping,Point
from shapely.ops import unary_union
R='/tmp/dq/'
A=pickle.load(open(R+'areas.pkl','rb'));feat=A['feat'];CH=json.load(open(R+'churches.json'))

def r1(v,d=2): return None if v is None else round(v,d)
def pct(a,b): return None if (a is None or b is None or b<1000) else 100*(a-b)/b
for x in feat:
    p=x['p20'] or 0;x['res']=p>=100
    tot=(x['m'] or 0)+(x['f'] or 0)
    x['M']=dict(pop=p,dens=p/x['area'] if x['area']>0.01 else None,chg15=pct(x['p20'],x['p15']),chg20=pct(x['p20'],x['p10']),
        men=100*x['m']/x['f'] if (x['f'] and tot>=500) else None,road=x['road'],line=x['line'],metro=x['metro'])
# gap: residents far from a church site
E=[x for x in feat if (x['p20'] or 0)>=1000 and x['road'] is not None]
def prank(vals):
    v=np.array(vals,float);o=v.argsort();r=np.empty(len(v));r[o]=np.arange(len(v))
    # ties -> mean
    for val in set(vals):
        idx=[i for i,q in enumerate(vals) if q==val]
        if len(idx)>1: r[idx]=np.mean(r[idx])
    return 100*r/(len(v)-1)
def score(parts): return np.mean(np.array(parts),axis=0)
road=[x['road'] for x in E];line=[x['line'] for x in E];pop=[x['p20'] for x in E];p20=[x['p15'] or 0 for x in E]
dens=[x['M']['dens'] or 0 for x in E];gro=[x['M']['chg15'] if x['M']['chg15'] is not None else 0 for x in E]
P_road,P_pop=prank(road),prank(pop)
main=score([P_road,P_pop])
V={'Straight-line distance instead of road distance':score([prank(line),P_pop]),
   'Residents in 2015 instead of 2020':score([P_road,prank(p20)]),
   'Add growth 2015–2020 as a third part':score([P_road,P_pop,prank(gro)]),
   'Residents per km² instead of residents':score([P_road,prank(dens)])}
def ranks(s): o=(-s).argsort();r=np.empty(len(s),int);r[o]=np.arange(1,len(s)+1);return r
RM=ranks(main);N=len(E);K=max(1,round(N*0.15))
def spear(a,b): return float(np.corrcoef(ranks(a),ranks(b))[0,1])
sens={k:[round(spear(main,v),3),int(len(set(np.where(ranks(v)<=K)[0])&set(np.where(RM<=K)[0])))] for k,v in V.items()}
allr=[RM]+[ranks(v) for v in V.values()]
top5=max(1,round(N*0.2))
for i,x in enumerate(E):
    rr=[int(r[i]) for r in allr]
    x['gr']=[int(RM[i]),min(rr),max(rr),[int(round(P_road[i])),int(round(P_pop[i]))]]
    x['M']['gap']=float(main[i]);x['cc']='l' if all(r<=top5 for r in rr) else ''
gap=dict(n=N,k=K,sens=sens,drop={})
# features
fs=[];secg={}
for x in feat:
    m={k:[r1(v,3 if k in('road','line','metro') else 2),None,bool(x['res']) and v is not None] for k,v in x['M'].items()}
    if 'gap' not in m: m['gap']=[None,None,False]
    g=x['g'].simplify(0.00012,preserve_topology=True)
    fs.append(dict(type='Feature',properties=dict(id='Z%d'%x['c'],n=x['n'],ar=x['ar'],code=x['c'],b=x['mun'],res=bool(x['res']),m=m,cc=x.get('cc',''),gr=x.get('gr'),
        site=CH['sites'][x['site']]['n'] if x.get('site') else '',p10=x['p10'],p15=x['p15'],p20=x['p20'],full=x['full'],mn=x['m'],wn=x['f'],pc=[round(x['pc'][0],5),round(x['pc'][1],5)],pcs=x['pcs'],km2=round(x['area'],2)),
        geometry=json.loads(json.dumps(mapping(g)),parse_float=lambda s:round(float(s),5))))
    secg.setdefault(x['mun'],[]).append(x['g'])
boro=[]
for s,gs in sorted(secg.items()):
    u=unary_union([g.buffer(0.0003) for g in gs]).buffer(-0.0003).simplify(0.0003)
    c=u.representative_point()
    boro.append(dict(type='Feature',properties=dict(n=s,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda s:round(float(s),5))))
# churches: fan-out for compound placements
from shapely.geometry import shape
polys=[(shape(f['geometry']),f['properties']) for f in fs]
byid={c['id']:c for c in CH['cong']}
fan={}
for c in CH['cong']:
    if c['p']=='compound':
        h=byid.get(c.get('host',''))
        base=(h['la'],h['lo']) if h and h.get('la') else (CH['sites'][c['site']]['la'],CH['sites'][c['site']]['lo'])
        k=fan.setdefault(base,0);fan[base]+=1
        if False: pass
        else:
            ang=math.radians(15+k*36);rr=0.00045 if k<10 else 0.0008;c['la']=round(base[0]+rr*math.cos(ang),6);c['lo']=round(base[1]+rr*1.1*math.sin(ang),6)
FN={k:n for k,n,_ in CH['fam']}
cong=[]
for c in CH['cong']:
    nt=b='';
    if c.get('la') is not None:
        for g,p in polys:
            if g.contains(Point(c['lo'],c['la'])): nt,b=p['n'],p['b'];break
    cong.append(dict(id=c['id'],n=c['n'],g=c['g'],fm=FN[c['g']],dn=c['t'],t=c['t'],tb='directory',a=c['a'],z='',b=b,nt=nt,la=c.get('la'),lo=c.get('lo'),p=c['p'],w=c['w'],ti=c['ti'],ev='',lt=c['lt'],src=c['src'],note=c['note'],host=byid[c['host']]['n'] if c.get('host') else '',site=CH['sites'][c['site']]['n'] if c.get('site') else ''))
D=dict(nta=dict(type='FeatureCollection',features=fs),boro=boro,fam=CH['fam'],cong=cong,lay=A['lay'],gap=gap,sites=CH['sites'])
json.dump(D,open(R+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D bytes',os.path.getsize(R+'D.json'),'ranked',N,'sens',sens)
G=sorted(E,key=lambda x:x['gr'][0])
for x in G[:15]: print(x['gr'],x['n'],x['p20'],round(x['road'],1),x['cc'])
print('robust',[x['n'] for x in E if x.get('cc')=='l'])
