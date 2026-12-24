# external checks written to checks.json (used in the Method section and the PR)
import json,pandas as pd,numpy as np,collections
from scipy.stats import spearmanr,pearsonr
W='/tmp/fr/'
D=json.load(open(W+'D_base.json'));C=json.load(open(W+'churches.json'))
rc=pd.read_csv(W+'check_religion.csv');rc['d']=rc.chr_grid-rc.chr_off
out={'religion':dict(n=len(rc),r=round(float(np.corrcoef(rc.chr_off,rc.chr_grid)[0,1]),4),mae=round(float(rc.d.abs().mean()),2),p95=round(float(rc.d.abs().quantile(.95)),2),pop_off=int(rc.pop_off.sum()),pop_grid=int(rc.pop_grid.sum()))}
out['befg']=C['befg'];out['drops']=C['drops']
# family labels vs census: share Catholic among Catholic+Protestant churches per district, vs share Catholic among members
k=collections.defaultdict(lambda:[0,0,0,0])
names={f['properties']['id']:f['properties']['b'] for f in D['feats']}
for c in D['cong']:
    if c.get('uid') and c['g'] in 'CE': k[names[c['uid']]][0 if c['g']=='C' else 1]+=1
for f in D['feats']:
    p=f['properties'];m=p['m']
    if m['pop'][0] and m['cath'][0] is not None:
        k[p['b']][2]+=m['pop'][0]*m['cath'][0];k[p['b']][3]+=m['pop'][0]*m['prot'][0]
x=[v[0]/(v[0]+v[1]) for v in k.values()];y=[v[2]/(v[2]+v[3]) for v in k.values()]
out['family_vs_census']=dict(n=len(x),spearman=round(spearmanr(x,y)[0],3),pearson=round(pearsonr(x,y)[0],3))
# population check against official Metropolregion figure
out['pop']=int(sum(f['properties']['m']['pop'][0] or 0 for f in D['feats']))
json.dump(out,open(W+'checks.json','w'),indent=1);print(json.dumps(out,indent=1))
