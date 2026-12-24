import pickle,json,math,numpy as np,shapely.wkb as W
from shapely.geometry import mapping,Point
from shapely.ops import unary_union
M=pickle.load(open('/tmp/ist/mah.pkl','rb'));A=pickle.load(open('/tmp/ist/access.pkl','rb'))
CH=json.load(open('/tmp/ist/churches.json'));C=CH['cong']
O=pickle.load(open('/tmp/ist/osm.pkl','rb'))
def rnd(g):
    def r(c):
        if isinstance(c,(list,tuple)) and c and isinstance(c[0],(int,float)): return [round(c[0],5),round(c[1],5)]
        return [r(x) for x in c]
    m=mapping(g);return {'type':m['type'],'coordinates':r(m['coordinates'])}
placed=[c for c in C if c['la'] is not None]
cxy=np.array([[c['la'],c['lo']] for c in placed])
def nearest(la,lo,f=None):
    best=None
    for c in placed:
        if f and c['g']!=f: continue
        d=math.hypot((c['la']-la)*111132,(c['lo']-lo)*84000)
        if best is None or d<best[0]: best=(d,c)
    return best
feats=[]
for i,(name,dist,g,pop,t) in enumerate(M['mah']):
    G=W.loads(g)
    gs=G.simplify(0.00025,preserve_topology=True)
    p=G.representative_point()
    # area km2 (equirectangular)
    from shapely.affinity import scale
    km2=scale(G,111.132*0.755,111.132,origin=(0,0)).area if False else G.area*111.132*111.132*0.755
    p22=pop['p22'] if pop else None;p13=pop['p13'] if pop else None;p17=pop['p17'] if pop else None
    res=bool(p22 and p22>=100)
    ok=res
    m={}
    m['pop']=[p22,None,ok]
    m['dens']=[round(p22/km2,1) if p22 and km2>0 else None,None,ok]
    m['chg13']=[round(100*(p22-p13)/p13,1) if p22 and p13 and p13>=1000 else None,None,ok]
    m['chg17']=[round(100*(p22-p17)/p17,1) if p22 and p17 and p17>=1000 else None,None,ok]
    ln,wk=A['any'][i]
    m['line']=[ln,None,ok];m['walk']=[wk,None,ok]
    nn={}
    for f in 'OACP':
        l,w=A[f][i];m['line'+f]=[l,None,ok]
        b=nearest(p.y,p.x,f);nn[f]=b[1]['id']
    b=nearest(p.y,p.x)
    nm=name.replace(' Mahallesi','')
    feats.append({'type':'Feature','properties':{'id':'N%03d'%i,'n':nm,'b':dist,'res':res,'m':m,'p13':p13,'p17':p17,'km2':round(km2,2),'nc':b[1]['id'],'nf':nn,'pc':[round(p.y,5),round(p.x,5)]},'geometry':rnd(gs)})
# church -> mahalle name (short)
for c in C: c['nt']=c['m'].replace(' Mahallesi','') if c.get('m') else ''; c['b']=c['d']
# gap: rank residents + distance among mahalle with >=1000 residents
R=[f['properties'] for f in feats if f['properties']['m']['pop'][0] and f['properties']['m']['pop'][0]>=1000]
def pr(vals):
    v=np.array(vals,float);o=v.argsort().argsort();return 100*o/(len(v)-1)
def score(pk,dk,extra=None):
    a=pr([r['m'][pk][0] for r in R]) if pk!='p17' else pr([r['p17'] or 0 for r in R])
    d=pr([dk(r) for r in R]);parts=[a,d]
    if extra: parts.append(pr([extra(r) for r in R]))
    return sum(parts)/len(parts),a,d
walkd=lambda r:r['m']['walk'][0] if r['m']['walk'][0] is not None else r['m']['line'][0]*1.3
main,pa,pd=score('pop',lambda r:r['m']['line'][0])
V={'Walking distance on the street network instead of straight-line distance':score('pop',walkd)[0],
   'Residents in 2017 instead of 2022':score('p17',lambda r:r['m']['line'][0])[0],
   'Add growth 2013\u20132022 as a third part':score('pop',lambda r:r['m']['line'][0],lambda r:r['m']['chg13'][0] if r['m']['chg13'][0] is not None else 0)[0],
   'Residents per km\u00b2 instead of residents':score('dens',lambda r:r['m']['line'][0])[0]}
rk=lambda s:(-np.array(s)).argsort().argsort()+1
r0=rk(main);K=round(len(R)*0.15)
from scipy.stats import spearmanr
sens={k:[round(float(spearmanr(main,v).correlation),3),int(len(set(np.where(r0<=K)[0])&set(np.where(rk(v)<=K)[0])))] for k,v in V.items()}
allr=[r0]+[rk(v) for v in V.values()];top5=len(R)/5
for j,r in enumerate(R):
    rs=[int(x[j]) for x in allr]
    r['m']['gap']=[round(float(main[j]),2),None,True]
    r['gr']=[rs[0],min(rs),max(rs),[round(float(pd[j])),round(float(pa[j]))]]
    r['cc']='l' if max(rs)<=top5 else ''
for f in feats:
    p=f['properties']
    if 'gap' not in p['m']: p['m']['gap']=[None,None,False];p['gr']=None;p['cc']=''
# districts
dist=[]
for n,g in M['a6']:
    G=W.loads(g);gs=G.simplify(0.0006,preserve_topology=True);c=G.representative_point()
    pop=sum(f['properties']['m']['pop'][0] or 0 for f in feats if f['properties']['b']==n)
    nc=sum(1 for c2 in C if c2['d']==n)
    dist.append({'type':'Feature','properties':{'n':n,'c':[round(c.y,4),round(c.x,4)],'pop':pop,'nc':nc},'geometry':rnd(gs)})
# rail + stations
COL={'subway':'#e2231a','light_rail':'#7c7358','tram':'#004f7d','funicular':'#7c7358','monorail':'#7c7358','rail':'#4a4f63'}
lines={}
for g,t in O['rail']:
    rw=t.get('railway')
    if rw=='rail' and t.get('usage')!='main': continue
    if rw not in COL or t.get('construction') or t.get('proposed'): continue
    lines.setdefault(rw,[]).append([[round(lo,5),round(la,5)] for la,lo in g])
LN={'subway':'Metro','light_rail':'Light rail','tram':'Tram','funicular':'Funicular','rail':'Marmaray and suburban rail'}
lay={'lines':[{'n':LN[k],'c':COL[k],'g':v} for k,v in lines.items() if k in LN],'st':[],'hs':[],'sch':[]}
ist=W.loads(pickle.load(open('/tmp/ist/ist_sel.pkl','rb'))['ist'])
seen=set()
for la,lo,t in O['st']:
    if t.get('railway')=='proposed' or t.get('station')=='proposed' or t.get('amenity')=='bus_station': continue
    if not ist.contains(Point(lo,la)): continue
    ferry=t.get('amenity')=='ferry_terminal'
    kind='Ferry pier' if ferry else {'subway':'Metro','tram':'Tram','light_rail':'Light rail','funicular':'Funicular','train':'Rail'}.get(t.get('station'),'Tram' if t.get('railway')=='tram_stop' else 'Rail')
    nm=t.get('name','')
    if not nm: continue
    key=(nm,kind,round(la,3),round(lo,3))
    if key in seen: continue
    seen.add(key)
    lay['st'].append([round(la,5),round(lo,5),nm,kind,0 if ferry else 1])
D={'nta':{'type':'FeatureCollection','features':feats},'boro':dist,'fam':[[a,b,c] for a,b,c in CH['fam']],'cong':C,'lay':lay,'gap':{'n':len(R),'k':K,'sens':sens}}
json.dump(D,open('/tmp/ist/D.json','w'),ensure_ascii=False,separators=(',',':'))
print('features',len(feats),'ranked',len(R),'K',K,'robust',sum(1 for r in R if r['cc']=='l'),'stations',len(lay['st']),'bytes',len(json.dumps(D,separators=(',',':'),ensure_ascii=False)))
print(sens)
