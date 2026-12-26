# Assemble the D object for jakarta/index.html: kelurahan + measures, kecamatan outlines, churches, layers, Gap Index.
import json,re,collections,sys,numpy as np
from shapely.geometry import shape,mapping,Point,LineString
from shapely.ops import unary_union
sys.path.insert(0,'/mnt/project-files/jakarta-church-map/build')
from denoms import FAM
W='/tmp/jkt/work/'
A=json.load(open(W+'areas.json'))['features']
cong=json.load(open(W+'churches.json'))
AC={'1200':json.load(open(W+'access.json')),'800':json.load(open(W+'access_800.json')),'1600':json.load(open(W+'access_1600.json'))}
R=lambda v:None if v is None else round(v,2)
cnt=collections.Counter()
KEYN={(f['properties']['b'],f['properties']['n']):f['properties']['id'] for f in A}
for c in cong:
    if c['la'] is not None and c['nt']: cnt[KEYN.get((c['b'],c['nt']))]+=1
rows={};M0={}
for f in A:
    p=f['properties'];sid=p['id'];ok=p['res'];m=p['m'];ac=AC['1200'].get(sid,{})
    pop=m['pop'][0] or 0
    mm={k:[v[0],None,ok and v[0] is not None] for k,v in m.items() if k not in('pop24','pop23','nchr')}
    mm['ch']=[R(1e4*cnt.get(sid,0)/pop) if pop else None,None,ok]
    mm['chn']=[cnt.get(sid,0),None,ok]
    mm['ppc']=[R(ac.get('ppc')),None,ok]
    mm['cppc']=[R(ac.get('cppc')),None,ok]
    mm['beyond']=[R(ac.get('beyond')),None,ok and ac.get('beyond') is not None]
    rows[sid]=mm;M0[sid]={k:v[0] for k,v in mm.items()}
# ---- Church Presence Gap Index, Jakarta version (see advice note): four parts, equal weight, ranked 0-100 across kelurahan
#  1 Christian residents per church within a 15-minute walk  2 residents with no listed church within a 15-minute walk
#  3 need = slum RW share (2023) and low schooling (2019) together  4 growth 2024-2025
# The share of residents who are not Christian is NOT a part here: in Jakarta it would rank Muslim neighbourhoods as "gaps".
E_=[f['properties']['id'] for f in A if f['properties']['res'] and 'Seribu' not in f['properties']['r']]
def pct(vals):
    v=np.array(vals,float);o=v.argsort().argsort();r=np.empty(len(v))
    for val in set(v.tolist()):
        idx=np.where(v==val)[0];r[idx]=o[idx].mean()
    return 100*r/(len(v)-1)
def comps(acckey='1200',need='mix'):
    ac=AC[acckey]
    MAXP=max(ac[s]['cppc'] for s in E_ if ac.get(s,{}).get('cppc'))
    cp=[ac[s]['cppc'] if ac.get(s,{}).get('cppc') else MAXP*1.5 for s in E_]
    by=[ac[s]['beyond'] for s in E_]
    gr=pct([M0[s]['chg'] if M0[s]['chg'] is not None else 0 for s in E_])
    k=pct([M0[s]['kum'] or 0 for s in E_]);e=pct([M0[s]['elow'] or 0 for s in E_])
    nd={'mix':(k+e)/2,'kum':k,'edu':e}[need]
    return np.vstack([pct(cp),pct(by),nd,gr]).T
C=comps();G=C.mean(1);rank=(-G).argsort().argsort()+1
rng=np.random.default_rng(20261222);Wt=rng.dirichlet([1,1,1,1],1000)
Rk=np.array([(-(C@w)).argsort().argsort()+1 for w in Wt])
lo,hi=np.percentile(Rk,5,axis=0).astype(int),np.percentile(Rk,95,axis=0).astype(int)
def spear(a,b):
    ra=np.argsort(np.argsort(a));rb=np.argsort(np.argsort(b));return float(np.corrcoef(ra,rb)[0,1])
N=len(E_);TOPK=round(N*0.15)
sens={}
for name,kw in [('Walk limit 10 minutes (800 m)',dict(acckey='800')),('Walk limit 20 minutes (1,600 m)',dict(acckey='1600')),('Need = slum neighbourhoods only',dict(need='kum')),('Need = low schooling only',dict(need='edu'))]:
    g2=comps(**kw).mean(1);sens[name]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
drop={}
for i,nm in enumerate(['Christian residents per church','Residents beyond a walk','Need','Growth']):
    g2=np.delete(C,i,1).mean(1);drop['Without '+nm.lower()]=[round(spear(G,g2),3),len(set(np.argsort(-G)[:TOPK])&set(np.argsort(-g2)[:TOPK]))]
top5=N//5;GR={};CC={}
for i,s in enumerate(E_):
    rows[s]['gap']=[round(float(G[i]),1),None,True]
    GR[s]=[int(rank[i]),int(lo[i]),int(hi[i]),[round(float(x)) for x in C[i]]]
    CC[s]='l' if hi[i]<=top5 else ''
for s in rows:
    if 'gap' not in rows[s]: rows[s]['gap']=[None,None,False]
print('ranked',N,'robust top fifth',sum(1 for v in CC.values() if v),'sens',sens,drop)
top=sorted(E_,key=lambda s:-rows[s]['gap'][0])[:12]
NM={f['properties']['id']:f['properties'] for f in A}
for s in top: print('  gap',rows[s]['gap'][0],NM[s]['n'],NM[s]['b'],GR[s],CC[s])
NF=[]
for f in A:
    p=f['properties'];sid=p['id']
    g=json.loads(json.dumps(shape(f['geometry']).simplify(0.00008).__geo_interface__),parse_float=lambda x:round(float(x),5))
    pr=dict(id=sid,n=p['n'],b=p['b'],r=p['r'],res=p['res'],m=rows[sid])
    if sid in GR: pr['gr']=GR[sid];pr['cc']=CC[sid]
    NF.append(dict(type='Feature',properties=pr,geometry=g))
# kecamatan outlines
byb=collections.defaultdict(list)
for f in A: byb[f['properties']['b']].append(shape(f['geometry']).buffer(0.00002))
BO=[]
for b,ps in sorted(byb.items()):
    u=unary_union(ps).buffer(-0.00002).simplify(0.0002);c=u.representative_point()
    BO.append(dict(type='Feature',properties=dict(n=b,c=[round(c.y,4),round(c.x,4)]),geometry=json.loads(json.dumps(mapping(u)),parse_float=lambda x:round(float(x),5))))
# ---- layers: rail (KRL Commuter Line, MRT, LRT Jakarta, LRT Jabodebek), stations, Christian schools
L=json.load(open(W+'osm_layers.json'))
dki=unary_union([shape(f['geometry']).buffer(0) for f in A if 'Seribu' not in f['properties']['r']]).buffer(0.01)
LINES=[];seen=set()
NETS={'KAI Commuter','MRT Jakarta','LRT Jakarta','Jabodebek LRT'}
for l in L['lines']:
    if l['network'] not in NETS: continue
    key=(l['network'],l['ref'])
    if key in seen: continue
    seen.add(key)
    gg=[]
    for seg in l['segs']:
        if len(seg)<2: continue
        ls=LineString(seg)
        if not ls.intersects(dki): continue
        gg.append([[round(y,4),round(x,4)] for x,y in ls.simplify(0.00015).coords])
    if gg: LINES.append(dict(n=(l['ref'] or '')+' '+{'KAI Commuter':'Commuter Line','MRT Jakarta':'MRT','LRT Jakarta':'LRT Jakarta','Jabodebek LRT':'LRT Jabodebek'}[l['network']],c=l['colour'] if (l['colour'] or '').startswith('#') else {'blue':'#2a6fdb','green':'#2e8b57','brown':'#8b5a2b','pink':'#e5649c','red':'#d32f2f'}.get((l['colour'] or '').lower(),'#555'),g=gg))
ST=[];sn=set()
for la,lo,t in L['st']:
    nm=t.get('name')
    if not nm or nm in sn or not dki.contains(Point(lo,la)): continue
    net=(t.get('network') or '')+' '+(t.get('operator') or '')
    if 'MRT' in net or t.get('subway')=='yes': kind='MRT station'
    elif 'LRT' in net or t.get('light_rail')=='yes' or t.get('station')=='light_rail': kind='LRT station'
    elif t.get('railway') in('station','halt'): kind='Commuter Line station'
    else: continue
    sn.add(nm);ST.append([round(la,5),round(lo,5),re.sub(r'^(Stasiun|Station)\s+','',nm),kind,1 if kind=='MRT station' else 0])
SCH=[]
for la,lo,t in L['sch']:
    nm=t.get('name') or ''
    if not nm or not dki.contains(Point(lo,la)) and not any(shape(f['geometry']).contains(Point(lo,la)) for f in A): continue
    s=(nm+' '+(t.get('operator') or '')).lower()
    if re.search(r'teolog|theolog|alkitab|bible|sekolah tinggi teologi|\bstt\b|seminari|seminary',s): cat=3
    elif re.search(r'katolik|katholik|santa |santo |st\. |tarakanita|kanisius|marsudirini|ursulin|fransiskus|xaverius|gonzaga|pangudi luhur|strada|regina pacis|mater dei|bellarminus|theresia|vincentius|santa ursula|desa putera|yos sudarso|budi mulia|abdi siswa|notre dame',s): cat=0
    elif re.search(r'penabur|\bbpk\b',s): cat=1
    elif re.search(r'kristen|christian|methodist|lutheran|advent|baptis|kalam kudus|pelita harapan|ipeka|bina bangsa|kanaan|tunas bangsa|pahoa',s) or t.get('religion')=='christian': cat=2
    else: continue
    SCH.append([round(la,5),round(lo,5),nm,cat,{'primary':'Primary','secondary':'Secondary'}.get(t.get('isced:level',''),'School') if cat!=3 else 'Theological college','',''])
print('lines',len(LINES),[l['n'] for l in LINES],'stations',len(ST),collections.Counter(s[3] for s in ST),'schools',collections.Counter(s[3] for s in SCH))
D=dict(nta=dict(type='FeatureCollection',features=NF),boro=BO,fam=FAM,cong=cong,lay=dict(lines=LINES,st=ST,hs=[],sch=SCH),gap=dict(n=N,sens=sens,drop=drop,top5=top5,topk=TOPK),acc={k:AC[k]['_all'] for k in AC})
json.dump(D,open(W+'D.json','w'),separators=(',',':'),ensure_ascii=False)
import os;print('D size',os.path.getsize(W+'D.json'),'churches',len(cong))
