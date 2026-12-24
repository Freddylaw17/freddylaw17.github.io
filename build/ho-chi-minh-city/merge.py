# De-duplicate: GCatholic + OpenStreetMap + Overture. Same family and (within 60 m, or within 300 m with the same core name).
import json,re,math,collections,unicodedata
import numpy as np
from scipy.spatial import cKDTree
W='/tmp/hcm/work/'
d=json.load(open(W+'cand.json'));gc=d['gc'];cand=d['cand']
def fold(s):
    s=(s or '').replace('Đ','D').replace('đ','d');return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^A-Z0-9 ]',' ',fold(s).upper())).strip()
GEN=r'\b(NHA THO|GIAO XU|GIAO HO|HO DAO|GX|NT|NHA NGUYEN|CHINH TOA|CHINH TOA|GIAO HAT|HAT|GIAO PHAN|GP|HOI THANH|TIN LANH|VIET NAM|HTTL|CHI HOI|MIEN NAM|CHURCH|PARISH|OF|THE|CHAPEL|THANH DUONG|GAN|QUAN|PHUONG|XA|HUYEN|TP|HCM|HO CHI MINH|SAI GON|BINH DUONG|VUNG TAU|BA RIA|CONG GIAO|CATHOLIC|\d+)\b'
def core(s): return re.sub(r'\s+',' ',re.sub(GEN,' ',norm(s))).strip()
SC=np.array([110950.,109300.])
def dist(a,b): return math.hypot((a['la']-b['la'])*SC[0],(a['lo']-b['lo'])*SC[1])
FAMOF=lambda c:'C' if c['g'] in('C','U') else c['g']
def same(a,b,dd):
    if FAMOF(a)!=FAMOF(b) and not ('U' in (a['g'],b['g'])):
        ov_c=(a['src']=='ov' and a['g']=='C' and not re.search(r'GIAO XU|GIAO HO',norm(a['n']))) or (b['src']=='ov' and b['g']=='C' and not re.search(r'GIAO XU|GIAO HO',norm(b['n'])))
        if not(ov_c and dd<150 and core(a['n'])==core(b['n'])): return False
    ca,cb=core(a['n']),core(b['n'])
    if dd<60: return True
    if FAMOF(a)=='C' and (a['src']=='ov' or b['src']=='ov') and dd<200: return True
    if ca and cb and (ca==cb or (len(ca)>4 and len(cb)>4 and (ca in cb or cb in ca))) and dd<300: return True
    sa,sb=set(ca.split()),set(cb.split())
    if sa and sb and len(sa&sb)/len(sa|sb)>=0.6 and dd<200: return True
    return False
K=[dict(c,src='gc',bld=True) for c in gc]+[c for c in cand if c['g'] not in('X','XA')]
P=np.array([[c['la'],c['lo']] for c in K])*SC;tr=cKDTree(P);par=list(range(len(K)))
def f(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
for i,j in sorted(tr.query_pairs(300),key=lambda p:dist(K[p[0]],K[p[1]])):
    a,b=f(i),f(j)
    if a==b: continue
    # never merge two GCatholic parishes
    ga=any(K[x]['src']=='gc' for x in range(len(K)) if False)
    if same(K[i],K[j],dist(K[i],K[j])): par[a]=b
grp=collections.defaultdict(list)
for i in range(len(K)): grp[f(i)].append(K[i])
out=[];split=0
for g in grp.values():
    gcs=[c for c in g if c['src']=='gc']
    if len(gcs)>1:  # keep GCatholic parishes apart; attach others to nearest
        split+=1
        for c in gcs: out.append(dict(c,members=[c]))
        for c in g:
            if c['src']!='gc': min((o for o in out[-len(gcs):]),key=lambda o:dist(o,c))['members'].append(c)
        continue
    osm=[c for c in g if c['src']=='osm'];ov=[c for c in g if c['src']=='ov']
    base=dict(gcs[0] if gcs else osm[0] if osm else max(ov,key=lambda c:c.get('conf',0)))
    if osm and gcs:
        base['la'],base['lo']=osm[0]['la'],osm[0]['lo']  # OSM building outline is the better pin
        base['gcn']=base['n'];base['n']=osm[0]['n']
    base['members']=g;out.append(base)
for o in out:
    g=o.pop('members');fams=[c['g'] for c in g if c['g'] not in('U',)]
    pf=[x for x in fams if x!='C']
    o['g']=('C' if any(c['src']=='gc' for c in g) else collections.Counter(pf).most_common(1)[0][0]) if pf else (collections.Counter(fams).most_common(1)[0][0] if fams else 'U')
    osm=[c for c in g if c['src']=='osm'];ov=[c for c in g if c['src']=='ov']
    o['osm']=';'.join(c['osm'] for c in osm);o['ov']=';'.join(c['ov'] for c in ov)
    o['bld']=any(c.get('bld') and c['src']=='osm' for c in g) or o['src']=='gc'
    if not o.get('w'): o['w']=next((c['w'] for c in g if c.get('w')),'')
    if not o.get('a'): o['a']=next((c['a'] for c in osm if c.get('a')),'')
    o['nsrc']=len(set(c['src'] for c in g));o['srcs']=sorted(set(c['src'] for c in g))
    if not o.get('en'): o['en']=next((c['en'] for c in osm if c.get('en')),'')
print('groups',len(out),'split',split,collections.Counter(o['g'] for o in out),collections.Counter(tuple(o['srcs']) for o in out))
json.dump(out,open(W+'merged.json','w'),ensure_ascii=False)
