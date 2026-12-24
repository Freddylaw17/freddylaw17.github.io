# De-duplicate OSM + Overture non-Catholic churches; check OSM/Overture Catholic parishes missing from GCatholic.
import json,re,math,collections,unicodedata
import numpy as np
from scipy.spatial import cKDTree
W='/tmp/mn/work/'
d=json.load(open(W+'cand.json'));cat=d['cat'];cand=d['cand']
def norm(s):
    s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().upper()
    return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9 ]',' ',s)).strip()
STOP=set('THE OF AND CHURCH CHRISTIAN MINISTRIES MINISTRY INC INTERNATIONAL INTL FELLOWSHIP CENTER CENTRE CITY PHILIPPINES MANILA QUEZON IGLESIA NG SA AT DE LA EVANGELICAL BORN AGAIN COMMUNITY FAMILY GLOBAL WORLDWIDE MAIN'.split())
def toks(s): return set(x for x in norm(s).split() if x not in STOP and len(x)>1)
SC=np.array([110950.,107600.])
def dist(a,b): return math.hypot((a['la']-b['la'])*SC[0],(a['lo']-b['lo'])*SC[1])
def same(a,b,dd):
    ta,tb=toks(a['n']),toks(b['n']);na,nb=norm(a['n']),norm(b['n'])
    if na==nb and dd<400: return True
    if not ta or not tb: return dd<30 and a['g']==b['g']
    j=len(ta&tb)/len(ta|tb);c=len(ta&tb)/min(len(ta),len(tb))
    if dd<150 and (j>=0.5 or c>=0.99): return True
    if dd<40 and a['g']==b['g'] and c>=0.5: return True
    return False
K=[c for c in cand if c['g'] not in ('C','X','XA')]
P=np.array([[c['la'],c['lo']] for c in K])*SC;tr=cKDTree(P)
par=list(range(len(K)))
def f(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
for i,j in tr.query_pairs(400):
    dd=dist(K[i],K[j])
    if same(K[i],K[j],dd): par[f(i)]=f(j)
grp=collections.defaultdict(list)
for i in range(len(K)): grp[f(i)].append(K[i])
out=[]
FR='IFGBWUDELO'
for g in grp.values():
    osm=[c for c in g if c['src']=='osm'];ov=[c for c in g if c['src']=='ov']
    base=dict(osm[0] if osm else max(ov,key=lambda c:c.get('conf',0)))
    fams=[c['g'] for c in g if c['g']!='I'];base['g']=collections.Counter(fams).most_common(1)[0][0] if fams else 'I'
    if not base['w']: base['w']=next((c['w'] for c in g if c['w']),'')
    base['ov']=';'.join(c['ov'] for c in ov);base['osm']=';'.join(c['osm'] for c in osm)
    base['ti']='m' if osm and ov else base['src'];base['nsrc']=len(g)
    if not osm: base['a']=''  # Overture addresses not shown (may be a home address)
    out.append(base)
print('kept non-Catholic',len(out),'from',len(K),collections.Counter(c['g'] for c in out),collections.Counter(c['ti'] for c in out))
# Catholic parishes from OSM/Overture far from any GCatholic entry
CP=np.array([[c['la'],c['lo']] for c in cat])*SC;ct=cKDTree(CP)
miss=[]
for c in cand:
    if c['g']!='C' or not re.search(r'PARISH|PAROKYA|PARROQUIA|CATHEDRAL|BASILICA|SHRINE',norm(c['n'])): continue
    dd,_=ct.query(np.array([c['la'],c['lo']])*SC)
    if dd>300: miss.append((round(dd),c['src'],c['n']))
add=[];seenn=set()
for c in cand:
    if c['g']!='C' or c['src']!='osm' or not re.search(r'PARISH|PAROKYA|PARROQUIA|CATHEDRAL|BASILICA|SHRINE',norm(c['n'])): continue
    dd,_=ct.query(np.array([c['la'],c['lo']])*SC)
    if dd<=300 or norm(c['n']) in seenn: continue
    if any(dist(c,a)<300 for a in add): continue
    seenn.add(norm(c['n']));x=dict(c);x.update(sub='',dn='',typ='Parish church (OpenStreetMap only)',ti='osm');add.append(x)
print('OSM Catholic parishes added',len(add),[a['n'] for a in add])
cat=cat+add
print('catholic parish-like far from GCatholic',len(miss));print(sorted(miss)[-40:])
json.dump(dict(cat=cat,oth=out,cmiss=miss),open(W+'merged.json','w'),ensure_ascii=False)
