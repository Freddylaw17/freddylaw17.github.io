# 145 Monitoring des Quartiers districts, 19 communes, residents (WorldPop 2025/2015 100 m scaled to Statbel region totals),
# census 2021 1 km grid rates (age, born abroad, work, arrivals) carried to districts through the 100 m residents
import json,numpy as np,rasterio,collections,pickle
from shapely.geometry import shape,Point,box
from shapely.strtree import STRtree
from shapely import wkb
from pyproj import Transformer
Q=json.load(open('raw/mq.geojson'))['features']
ADM=[(t,wkb.loads(g,hex=True)) for t,g in json.load(open('osm_admin.json')) if t.get('admin_level')=='8' and str(t.get('ref:INS','')).startswith('21')]
assert len(ADM)==19,len(ADM)
EN={}
for t,g in ADM:
    fr,nl=t['name:fr'],t['name:nl'];EN[t['ref:INS']]=dict(fr=fr,nl=nl,en=fr if fr==nl else f'{fr} / {nl}',g=g)
EN['21004']['en']='City of Brussels';EN['21004']['fr']='Bruxelles-Ville';EN['21004']['nl']='Brussel-Stad'
import re
SMALL={'De','La','Le','Les','Du','Des','Aux','Au','Et','Van','Der','Den','Het','Ten','Ter','Op','En','Sur','Sous','D','L'}
FIX={'Veterinaire':'Vétérinaire','Moliere':'Molière','Chaussee':'Chaussée','Cimetiere':'Cimetière','Hopital':'Hôpital','Francais':'Français','Hotel':'Hôtel','Etangs':'Étangs','Etterbeek':'Etterbeek','Neerpede':'Neerpede','Az-Jette':'AZ Jette','Ulb':'ULB','Vub':'VUB','Chu':'CHU','Ceria':'CERIA','Coovi':'COOVI','Nato':'NATO','Otan':'OTAN','Eglise':'Église','Gare':'Gare','Etoile':'Étoile','Square':'Square','Leopold':'Léopold','Royale':'Royale','Senne':'Senne','Begijnhof':'Begijnhof','Beguinage':'Béguinage','Chateau':'Château','Ecole':'École','Universite':'Université','Universitaire':'Universitaire','Theatre':'Théâtre','Elisabeth':'Élisabeth','Genevieve':'Geneviève','Josaphat':'Josaphat','Reine':'Reine','Pere':'Père','Vivier':'Vivier','Hopitaux':'Hôpitaux','Merode':'Mérode','Medecins':'Médecins','Genie':'Génie','Defense':'Défense','Cite':'Cité','Prefecture':'Préfecture','Esperance':'Espérance','Senat':'Sénat','Pres':'Prés','Ste':'Ste','Ixelles':'Ixelles'}
def nice(x):
    w=re.split(r'(\W+)',x.title());o=[]
    for k,t in enumerate(w):
        if k>0 and t in SMALL: t=t.lower()
        o.append(FIX.get(t,t))
    s=''.join(o);s=re.sub(r'\b(Ii|Iii|Iv)\b',lambda m:m.group(1).upper(),s);s=re.sub(r"\b([dl])'(\w)",lambda m:m.group(1)+"'"+m.group(2).upper(),s)
    return s[0].upper()+s[1:]
A=[]
for f in Q:
    p=f['properties'];g=shape(f['geometry']).buffer(0)
    best=max(EN,key=lambda k:EN[k]['g'].intersection(g).area)
    fr,nl=nice(p['namefre']),nice(p['namedut'])
    A.append(dict(id='MDQ%03d'%int(p['mdzone']),fr=fr,nl=nl,g=g,c=best))
REG=__import__('shapely.ops',fromlist=['x']).unary_union([a['g'] for a in A])
TR=STRtree([a['g'] for a in A])
def cells(fn):
    with rasterio.open(fn) as r:
        w=r.window(4.24,50.75,4.50,50.93);arr=r.read(1,window=w);tf=r.window_transform(w)
    arr=np.where(arr>0,arr,0);ys,xs=np.nonzero(arr)
    lo=tf.c+(xs+0.5)*tf.a;la=tf.f+(ys+0.5)*tf.e
    return la,lo,arr[ys,xs]
P25=cells('raw/wp25.tif');P15=cells('raw/wp15.tif')
def assign(la,lo):
    out=np.full(len(la),-1)
    for k,(y,x) in enumerate(zip(la,lo)):
        c=TR.query(Point(x,y),predicate='within')
        if len(c): out[k]=c[0]
    return out
a25=assign(P25[0],P25[1]);a15=assign(P15[0],P15[1])
OFF26,OFF16=1255834,1187890
s25=P25[2][a25>=0].sum();s15=P15[2][a15>=0].sum();print('wp sums',s25,s15)
k25=OFF26/s25;k15=OFF16/s15
pop=np.zeros(len(A));p15=np.zeros(len(A))
np.add.at(pop,a25[a25>=0],P25[2][a25>=0]*k25);np.add.at(p15,a15[a15>=0],P15[2][a15>=0]*k15)
# census 1 km grid
tr=Transformer.from_crs(4326,3035,always_xy=True)
G=collections.defaultdict(dict)
for line in open('raw/bxgrid.csv'):
    v,n,e,x=line.strip().split(',');G[(int(n),int(e))][v]=float(x) if x not in('','NA') else np.nan
xs,ys=tr.transform(P25[1],P25[0])
key=[(int(y//1000*1000),int(x//1000*1000)) for x,y in zip(xs,ys)]
VARS=['T','Y_LT15','Y15-64','Y_GE65','EMP','EU_OTH','OTH','CHG_OUT','NAT']
agg=np.zeros((len(A),len(VARS)))
miss=0
for k,(kk,ai,w) in enumerate(zip(key,a25,P25[2])):
    if ai<0: continue
    c=G.get(kk)
    if not c or not c.get('T') or c['T']<=0: miss+=1;continue
    for j,v in enumerate(VARS): agg[ai,j]+=w*k25*(c.get(v,np.nan) if c.get(v,-1)>=0 else np.nan)/c['T']
print('cells without census',miss)
G11={}
for line in open('raw/bx2011.csv'):
    n,e,v=line.strip().split(',');G11[(int(n),int(e))]=float(v)
p11=np.zeros(len(A));p21=np.zeros(len(A))
for kk,ai,w in zip(key,a25,P25[2]):
    if ai<0: continue
    c=G.get(kk);t21=c.get('T') if c else None
    if not t21 or t21<=0: continue
    p21[ai]+=w;p11[ai]+=w*G11.get(kk,0)/t21
for i,a in enumerate(A):
    a['pop']=float(pop[i]);a['p15']=float(p15[i])
    t=agg[i,0]
    a['u15'],a['o65']=(100*agg[i,1]/t,100*agg[i,3]/t) if t>0 else (None,None)
    a['abroad']=100*(agg[i,5]+agg[i,6])/t if t>0 else None
    a['noneu']=100*agg[i,6]/t if t>0 else None
    a['arr']=100*agg[i,7]/t if t>0 else None
    a['nowork']=100*(1-agg[i,4]/agg[i,2]) if t>0 and agg[i,2]>0 else None
    a['chg']=100*((p21[i]/p11[i])**(1/10)-1) if p11[i]>0 and pop[i]>=200 else None
    a['geom']=a.pop('g').wkt
json.dump(A,open('areas.json','w'),ensure_ascii=False)
json.dump({k:dict(en=v['en'],fr=v['fr'],nl=v['nl'],geom=v['g'].wkt) for k,v in EN.items()},open('communes.json','w'),ensure_ascii=False)
pts=[(float(la),float(lo),float(w*k25),int(ai)) for la,lo,w,ai in zip(P25[0],P25[1],P25[2],a25) if ai>=0]
pickle.dump(pts,open('grid25.pkl','wb'))
print(len(A),round(sum(a['pop'] for a in A)),sorted((round(a['pop']),a['fr']) for a in A)[:5])
for a in sorted(A,key=lambda a:-a['pop'])[:5]: print(a['fr'],round(a['pop']),a['u15'],a['abroad'],a['nowork'],a['chg'],a['arr'])
