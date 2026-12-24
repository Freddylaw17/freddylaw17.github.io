# Residents 2026 (model): each parish's Census 2011 count x one city-wide factor (Kontur 1 Dec 2026 total / Census 2011
# total), then shared out inside the parish by the Kontur grid. Keeps the official parish split; the factor is the only
# assumption about change since 2011 (emigration), and it is the same for every parish.
import pickle,json,unicodedata,numpy as np
W='/tmp/ca/work/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']; D=A['dist']
C=json.load(open(W+'c2011.json'))
def nm(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().upper().strip()
ALIAS={'FILAS DE MARICHE':'FILA DE MARICHES'}
for d in D: d['c11']=C[ALIAS.get(nm(d['n']),nm(d['n']))]
KT=sum(a['pop'] for a in areas); CT=sum(d['c11'] for d in D); K=KT/CT
print('Kontur',KT,'Census 2011',CT,'factor',round(K,4))
for d in D:
    X=[a for a in areas if a['u']==d['u']]; tot=round(d['c11']*K); s=sum(a['pop'] for a in X)
    raw=[a['pop']*tot/s for a in X]; fl=[int(x) for x in raw]; rem=tot-sum(fl)
    for j in np.argsort([-(x-int(x)) for x in raw])[:rem]: fl[j]+=1
    for a,v in zip(X,fl): a['kpop']=a['pop']; a['pop']=v
    d['kont']=s; d['pop']=tot
print('total',sum(a['pop'] for a in areas))
for d in sorted(D,key=lambda d:-d['pop'])[:8]: print(d['n'],d['c11'],d['kont'],d['pop'])
A['K']=K; A['KT']=KT; A['CT']=CT
pickle.dump(A,open(W+'areas.pkl','wb'))
