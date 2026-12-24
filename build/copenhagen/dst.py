# Statistics Denmark (StatBank API) parish tables for the 17 municipalities of Byen København + Københavns omegn
import json,re,subprocess,io,pandas as pd
R='/tmp/cp/raw/'
MUN=['København','Københavns','Frederiksberg','Gentofte','Lyngby-Taarbæk','Gladsaxe','Herlev','Rødovre','Hvidovre','Brøndby','Glostrup','Albertslund','Vallensbæk','Ishøj','Høje-Taastrup','Ballerup','Tårnby','Dragør']
T=json.load(open(R+'ti_KM1.json'))['variables'][0]['values']
P=[]
for x in T:
    m=re.match(r'(\d+) (.*) \(([^()]*?)( Municipality| Kommune)\)\s*$',x['text'])
    if m and m.group(3) in MUN: P.append(dict(kode=x['id'],navn=m.group(2),kom=m.group(3).replace('Københavns','København')))
print(len(P),'parishes');json.dump(P,open(R+'parishes.json','w'),ensure_ascii=False)
ids=[p['kode'] for p in P]
def get(table,vars):
    body=dict(table=table,format='BULK',lang='en',variables=[dict(code='SOGN',values=ids)]+[dict(code=k,values=v) for k,v in vars.items()])
    r=subprocess.run(['curl','-s','-m','300','-X','POST','-H','Content-Type: application/json','-d',json.dumps(body),'https://api.statbank.dk/v1/data'],capture_output=True,text=True).stdout
    df=pd.read_csv(io.StringIO(r),sep=';');df.to_csv(R+table+'.csv',index=False);print(table,df.shape);return df
get('KM1',{'FKMED':['F','U'],'Tid':['2016K1','2021K1','2026K4']})
get('SOGN1',{'KØN':['*'],'ALDER':['*'],'Tid':['2016','2021','2026']})
get('KMSTA001',{'HERKOMST':['*'],'FKMED':['*'],'Tid':['2026']})
get('KMSTA005',{'SOCIO':['*'],'FKMED':['*'],'Tid':['2025']})
