import pickle,sys,math,re,collections
sys.path.insert(0,'/tmp/sp/build');from classify import classify,norm
import numpy as np
from scipy.spatial import cKDTree
M=pickle.load(open('work/cnefe_merged.pkl','rb'));m=M['m']
ov=pickle.load(open('work/cands.pkl','rb'))['ov']
for o in ov: o['k']='C' if o['k']=='Cw' else o['k']
ovc=[o for o in ov if o['k'] not in ('XO','XN','XA','XU')]
P=lambda la,lo:[lo*math.cos(math.radians(-23.55))*111320,la*110574]
T=cKDTree(np.array([P(o['la'],o['lo']) for o in ovc]))
STOP=set('IGREJA EVANGELICA DE DA DO DOS DAS E A O EM MINISTERIO COMUNIDADE TEMPLO SAO PAULO SP'.split())
def toks(s): return set(t for t in norm(s).split() if t not in STOP and len(t)>2)
cand=[]
for i,c in enumerate(m):
    for j in T.query_ball_point(P(c["la"],c["lo"]),120 if c["k"]=="C" else 80):
        o=ovc[j];d=math.dist(P(c['la'],c['lo']),P(o['la'],o['lo']))
        same=o['k']==c['k'];gen=c['k'] in ('I','F') and o['k'] not in ('?',)
        tk=len(toks(c['desc'])&toks(o['name']))
        if not(same or gen or tk>=2): continue
        if o['k']=='?' and tk==0: continue
        if not same and tk==0 and d>35: continue
        if d>80 and not same: continue
        if c['k'] not in ('I','F') and o['k'] not in (c['k'],'?','I','F'): continue  # conflicting specific families
        sc=(3 if same else 1)+tk-d/40
        cand.append((sc,i,j,d))
cand.sort(reverse=True);ui=set();uj=set();n=0
for sc,i,j,d in cand:
    if i in ui or j in uj: continue
    ui.add(i);uj.add(j);c=m[i];o=ovc[j]
    c['ov']=dict(id=o['id'],name=o['name'],k=o['k'],w=o['w'],d=round(d),conf=o['conf'],tk=len(toks(c['desc'])&toks(o['name'])))
up=collections.Counter()
for c in m:
    c['k0']=c['k']
    o=c.get('ov')
    if o and c['k'] in ('I','F') and o['k'] not in ('I','F','?',c['k']):
        c['k']=o['k'];up[(c['k0'],o['k'])]+=1
print('matched',len(ui),'of',len(m),'; overture used',len(uj),'of',len(ovc))
print('upgraded',sum(up.values()),up.most_common(20))
print(collections.Counter(c['k'] for c in m))
un=[o for j,o in enumerate(ovc) if j not in uj]
print('overture unmatched',len(un),collections.Counter(o['k'] for o in un).most_common())
pickle.dump(dict(m=m,ov_un=un,excl=M['excl'],allc=M['allc']),open('work/matched.pkl','wb'))
