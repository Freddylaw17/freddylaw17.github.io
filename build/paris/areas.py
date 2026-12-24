import json,csv,collections,math,numpy as np,pandas as pd
from shapely.geometry import shape,mapping,Point
from shapely.ops import unary_union
R='/tmp/pa/raw/';W='/tmp/pa/'
D4=('75','92','93','94')
fs=[]
for d in D4: fs+=json.load(open(R+f'iris_{d}.json'))['features']
# Pierrefitte-sur-Seine merged into Saint-Denis on 1 Jan 2025: census still uses 93059xxxx
for f in fs:
    p=f['properties']
    if p['code_iris'].startswith('9306616'): p['code_iris']='9305901'+p['code_iris'][-2:]
def rd(fn):
    out={}
    for x in csv.DictReader(open(R+fn,encoding='utf-8'),delimiter=';'):
        if x['IRIS'][:2] in D4: out[x['IRIS']]=x
    return out
P=rd('base-ic-evol-struct-pop-2022.CSV'); L=rd('base-ic-logement-2022.CSV'); F=rd('BASE_TD_FILO_IRIS_2021_DISP.csv')
x16=pd.read_excel(R+'base-ic-evol-struct-pop-2016.xls',skiprows=5,dtype={'IRIS':str,'COM':str})
x16=x16[x16.IRIS.str[:2].isin(D4)]
P16=dict(zip(x16.IRIS,x16.P16_POP))
# commune-level 2016 by commune of 2016 (Paris arrondissements are stable)
f=lambda x,k: float(x[k]) if x.get(k) not in (None,'','s','nd') else None
def fr(x,k):
    v=x.get(k)
    if v in (None,'','s','nd','ns'): return None
    try: return float(v.replace(',','.'))
    except: return None
COMNAME={}
for ft in fs:
    p=ft['properties']; c=p['code_insee']
    n=p['nom_commune']
    if c.startswith('751'):
        k=int(c[3:]); n='Paris '+str(k)+('er' if k==1 else 'e')
    COMNAME[c]=n
COMNAME['93059']='Saint-Denis'  # merged commune
DEP={'75':'Paris','92':'Hauts-de-Seine','93':'Seine-Saint-Denis','94':'Val-de-Marne'}
areas=[]
for ft in fs:
    p=ft['properties'];code=p['code_iris'];x=P[code];l=L[code];fi=F.get(code,{})
    pop=float(x['P22_POP'])
    com=x['COM']; comname=COMNAME.get(p['code_insee'],p['nom_commune'])
    if com=='93059': comname='Saint-Denis'
    g=shape(ft['geometry'])
    m={}
    m['pop']=pop
    pc=lambda a,b: round(100*a/b,2) if b and b>0 else None
    m['u15']=pc(float(x['P22_POP0014']),pop); m['o65']=pc(float(x['P22_POP65P']),pop)
    m['imm']=pc(float(x['P22_POP_IMM']),pop); m['etr']=pc(float(x['P22_POP_ETR']),pop)
    rp=float(l['P22_RP'] or 0)
    m['hlm']=pc(float(l['P22_RP_LOCHLMV'] or 0),rp); m['own']=pc(float(l['P22_RP_PROP'] or 0),rp)
    m['pov']=fr(fi,'DISP_TP6021'); m['med']=fr(fi,'DISP_MED21')
    p16=P16.get(code)
    m['chg']=round(100*(pop-p16)/p16,2) if p16 and p16>=500 else None
    m['p16']=p16
    areas.append(dict(id=code,n=p['nom_iris'],com=com,b=comname,dep=DEP[com[:2]],typ=x['TYP_IRIS'],m=m,geom=g))
print(len(areas),sum(a['m']['pop'] for a in areas))
print('pov missing among pop>=1000',sum(1 for a in areas if a['m']['pop']>=1000 and a['m']['pov'] is None))
print('chg missing among pop>=1000',sum(1 for a in areas if a['m']['pop']>=1000 and a['m']['chg'] is None))
import pickle;pickle.dump(areas,open(W+'areas.pkl','wb'))
