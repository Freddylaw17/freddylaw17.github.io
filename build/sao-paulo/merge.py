import csv,sys,re,math,collections,pickle,json
sys.path.insert(0,'/tmp/sp/build');from classify import classify,norm,FAM
import numpy as np
from scipy.spatial import cKDTree
rows=[]
for f,sp in [('raw/cnefe_relig.csv','8'),('raw/cnefe_other_church.csv','6')]:
    for r in csv.DictReader(open(f)):
        k=classify(r['DSC_ESTABELECIMENTO']);k='C' if k=='Cw' else k
        num=r['NUM_ENDERECO'];num='' if num in ('0','') else num
        st=' '.join(x for x in [r['NOM_TIPO_SEGLOGR'],r['NOM_TITULO_SEGLOGR'],r['NOM_SEGLOGR']] if x)
        rows.append(dict(id=r['COD_UNICO_ENDERECO'],sp=r['COD_ESPECIE'],desc=r['DSC_ESTABELECIMENTO'],k=k,la=float(r['LATITUDE']),lo=float(r['LONGITUDE']),geo=r['NV_GEO_COORD'],
          st=st,num=num,mod=r['DSC_MODIFICADOR'],cep=r['CEP'],bairro=r['DSC_LOCALIDADE'],dist=r['COD_DISTRITO'],setor=r['COD_SETOR']))
allc=collections.Counter(r['k'] for r in rows);print('all',len(rows),allc)
keep=[r for r in rows if r['k'] not in ('XO','XN','XA','XU','?')]
SPEC={'I':0,'F':1}
def rank(r): return (r['sp']=='8', SPEC.get(r['k'],2), len(r['desc']))
# 1) same street + number -> one church
g=collections.defaultdict(list)
for r in keep:
    key=(norm(r['st']),r['num'],r['mod']) if r['num'] else ('id',r['id'])
    g[key].append(r)
m1=[]
for key,L in g.items():
    L.sort(key=rank,reverse=True);b=dict(L[0]);b['n_addr']=len(L);b['alt']=[x['desc'] for x in L[1:]];m1.append(b)
print('after same-address',len(m1))
# 2) within 20 m: merge same family, or where one side is generic
xy=np.array([[r['lo']*math.cos(math.radians(-23.55))*111320,r['la']*110574] for r in m1]);T=cKDTree(xy)
par=list(range(len(m1)))
def f(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
for i,j in T.query_pairs(20):
    a,b=m1[i],m1[j]
    if a['k']==b['k'] or 'I' in (a['k'],b['k']):
        par[f(i)]=f(j)
grp=collections.defaultdict(list)
for i in range(len(m1)): grp[f(i)].append(m1[i])
m2=[]
for L in grp.values():
    L.sort(key=rank,reverse=True);b=dict(L[0]);b['alt']=b['alt']+[x['desc'] for x in L[1:]]+sum([x['alt'] for x in L[1:]],[]);b['n_addr']=sum(x['n_addr'] for x in L);m2.append(b)
print('after 20 m merge',len(m2),collections.Counter(r['k'] for r in m2))
pickle.dump(dict(m=m2,excl=collections.Counter(r['k'] for r in rows if r['k'] in ('XO','XN','XA','XU','?')),allc=allc),open('work/cnefe_merged.pkl','wb'))
