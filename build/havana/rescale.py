# Residents (model, dated 31 Dec 2023): ONEI effective population of La Habana province on 31 Dec 2023 (1,814,207;
# ONEI "Resultados del cálculo de la población efectiva al cierre del 2023"), shared among the 15 municipalities by
# their ONEI resident estimates of 31 Dec 2022 (Anuario Demográfico, via citypopulation.de), then shared out inside each
# municipality by the Kontur 1 Dec 2026 population grid. ONEI has published no effective population by municipality.
import pickle,numpy as np
W='/tmp/hv/work/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']; D=A['dist']
E22={'Arroyo Naranjo':206918,'Boyeros':204003,'Centro Habana':132451,'Cerro':124994,'Cotorro':83115,'Diez de Octubre':199933,'Guanabacoa':128666,'La Habana del Este':173457,'La Habana Vieja':79845,'La Lisa':147415,'Marianao':134057,'Playa':178601,'Plaza de la Revolución':139135,'Regla':44185,'San Miguel del Padrón':161072}
PROV=1814207; T22=sum(E22.values()); assert T22==2137847,T22
K=PROV/T22
raw={d['n']:E22[d['n']]*K for d in D}; fl={k:int(v) for k,v in raw.items()}
for k in sorted(raw,key=lambda k:-(raw[k]-int(raw[k])))[:PROV-sum(fl.values())]: fl[k]+=1
for d in D:
    X=[a for a in areas if a['u']==d['u']]; tot=fl[d['n']]; s=sum(a['pop'] for a in X)
    r=[a['pop']*tot/s for a in X]; f=[int(x) for x in r]
    for j in np.argsort([-(x-int(x)) for x in r])[:tot-sum(f)]: f[j]+=1
    for a,v in zip(X,f): a['kpop']=a['pop']; a['pop']=v
    d['kont']=s; d['pop']=tot; d['e22']=E22[d['n']]
print('factor',round(K,4),'total',sum(a['pop'] for a in areas),'kontur',sum(a['kpop'] for a in areas))
for d in sorted(D,key=lambda d:-d['pop']): print(d['n'],d['e22'],d['kont'],d['pop'])
A['K']=K; A['PROV']=PROV; A['T22']=T22; A['KT']=sum(a['kpop'] for a in areas)
pickle.dump(A,open(W+'areas.pkl','wb'))
