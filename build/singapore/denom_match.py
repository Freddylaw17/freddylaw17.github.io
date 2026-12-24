import json,re,difflib
W='/tmp/sg/'
def nz(s):
    s=s.lower().replace('’',"'").replace('&','and')
    s=re.sub(r'\((singapore|cefc|sembpres)\)|\bltd\b|\blimited\b|\bthe\b|\bsingapore\b|[^a-z0-9 ]',' ',s)
    s=s.replace('assembly of god church','assembly of god')
    return ' '.join(s.split())
R=json.load(open(W+'nccs_members.json'))
C=json.load(open(W+'churches_prenom.json'))['cong']
idx={}
for c in C: idx.setdefault(nz(c['n']),[]).append(c)
out=[];miss=[]
for n,g,lab in R:
    k=nz(n); m=idx.get(k)
    if not m:
        cand=difflib.get_close_matches(k,list(idx),n=1,cutoff=0.9)
        if cand: m=idx[cand[0]]
    if m:
        for c in m: out.append((c['id'],c['n'],c['g'],n,g,lab))
    else: miss.append((n,lab))
json.dump(out,open(W+'nccs_matched.json','w'))
print('matched',len(out),'missing',len(miss))
for o in out:
    if o[4] and o[2]!=o[4]: print('CHANGE',o)
print('--- congregational members currently I:')
for o in out:
    if not o[4] and o[2]=='I': print(o[1])
print('--- missing'); print(miss)
