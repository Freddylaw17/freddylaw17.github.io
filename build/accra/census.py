import json,sys;sys.path.insert(0,'/tmp/acc/build');from gss import meta,get,flat
m=meta('religious_affiliation');L=list(m['dimension']['Geographic_Area']['category']['label'])
i=L.index('Greater Accra');j=L.index('Volta');GA=L[i:j];print(len(GA))
O={}
d=get('religious_affiliation',{'Religious_Affiliation':list(m['dimension']['Religious_Affiliation']['category']['label']),'Education':['Total'],'Locality':['All Locality Types'],'Geographic_Area':GA,'Sex':['Both sexes'],'Age':['All ages']})
for k,v in flat(d): O.setdefault(k['Geographic_Area'],{})['rel_'+k['Religious_Affiliation'][:12]]=v
d=get('religious_affiliation',{'Religious_Affiliation':['Total'],'Education':['Total'],'Locality':['All Locality Types'],'Geographic_Area':GA,'Sex':['Both sexes'],'Age':['0 years to 14 years','65 years and older']})
for k,v in flat(d): O[k['Geographic_Area']]['age_'+k['Age'][:6]]=v
m2=meta('MPI1');GA2=[g for g in m2['dimension']['Geographic_Area']['category']['label'] if g in GA]
d=get('MPI1',{'poverty_measure':list(m2['dimension']['poverty_measure']['category']['label']),'locality':['All locality types'],'Geographic_Area':GA2})
for k,v in flat(d): O[k['Geographic_Area']]['mpi_'+k['poverty_measure'][:12]]=v
json.dump(O,open('/tmp/acc/raw/census2021.json','w'),indent=0)
for g,v in O.items(): print(g,v)
