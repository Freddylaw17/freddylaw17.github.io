import json,pickle,re,difflib
from churches import norm
C=pickle.load(open('/tmp/pa/cong.pkl','rb'))['cong']
par=json.load(open('/tmp/pa/raw/paris_paroisses.json'))
names=[t for h,t in par]
i=names.index('Saint-Eustache'); j=names.index('Saint-Jean Bosco')
par=names[i:j+1]
cat=[c for c in C if c['g']=='C' and c['area']['com'].startswith('751')]
def key(s):
    s=s.replace('’',' ').replace("'",' ').replace('Sainte-Madeleine','Madeleine')
    return re.sub(r'\b(EGLISE|PAROISSE|BASILIQUE|DE|DU|DES|LA|LE|L|D|ET)\b','',norm(s.replace('N D','Notre Dame'))).replace(' ','')
ck=[key(c['n'])+' '+key(c['dn']) for c in cat]
miss=[]
for p in par:
    k=key(p.split(' - ')[0])
    if not any(k in x for x in ck): miss.append(p)
print('Paris diocese parishes',len(par),'found',len(par)-len(miss),'missing',miss)
print('Catholic places in Paris on map',len(cat))
