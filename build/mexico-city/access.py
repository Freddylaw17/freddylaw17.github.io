# Walking access by two-step floating catchment, residents placed on census blocks (manzanas), 1,200 m on foot = 866 m straight line (OSM detour 1.385).
import pickle,numpy as np,math,collections,csv,shapefile
from pyproj import Transformer
from scipy.spatial import cKDTree
W='/tmp/mx/work/';R='/tmp/mx/raw/';MG=R+'mg09/conjunto_de_datos/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']; idx={a['id']:i for i,a in enumerate(areas)}
C=pickle.load(open(W+'cong.pkl','rb'))['cong']
pop={}
for r in csv.DictReader(open(R+'ageb09/ageb_mza_urbana_09_cpv2020/conjunto_de_datos/conjunto_de_datos_ageb_urbana_09_cpv2020.csv',encoding='utf-8-sig')):
    if r['MZA'] not in('000',) and r['AGEB']!='0000':
        try: p=float(r['POBTOT'])
        except: p=0
        if p>0: pop['09'+r['MUN']+r['LOC']+r['AGEB']+r['MZA']]=p
tr=Transformer.from_crs(open(MG+'09m.prj').read(),'EPSG:4326',always_xy=True)
pts=[];pw=[];pa=[];seen=collections.Counter()
for sr in shapefile.Reader(MG+'09m',encoding='latin1').iterShapeRecords():
    k=sr.record['CVEGEO']; p=pop.get(k)
    if not p: continue
    xs=[q[0] for q in sr.shape.points]; ys=[q[1] for q in sr.shape.points]
    lo,la=tr.transform(sum(xs)/len(xs),sum(ys)/len(ys))
    ai=idx.get(k[:13])
    if ai is None: continue
    pts.append((lo*104900,la*110780)); pw.append(p); pa.append(ai); seen[ai]+=p
# rural AGEB residents and urban blocks with withheld counts: spread the AGEB remainder over a grid inside it
from shapely import vectorized
for i,a in enumerate(areas):
    rest=(a['c']['POBTOT'] or 0)-seen[i]
    if rest<=50: continue
    g=a['geom'];x0,y0,x1,y1=g.bounds;st=150/110780;stx=150/104900
    X,Y=np.meshgrid(np.arange(x0+stx/2,x1,stx),np.arange(y0+st/2,y1,st)); X=X.ravel();Y=Y.ravel()
    m=vectorized.contains(g,X,Y) if len(X) else np.array([],bool)
    if m.sum()==0: c=g.representative_point(); X=np.array([c.x]);Y=np.array([c.y]);m=np.array([True])
    for x,y in zip(X[m],Y[m]): pts.append((x*104900,y*110780)); pw.append(rest/m.sum()); pa.append(i)
pts=np.array(pts);pw=np.array(pw);pa=np.array(pa)
print('points',len(pts),'residents',round(pw.sum()))
cx=np.array([(c['lo']*104900,c['la']*110780) for c in C])
T=cKDTree(pts)
def run(L,ws=None):
    near=T.query_ball_point(cx,r=L); Acc=np.zeros(len(pts)); Rj=np.zeros(len(C))
    for j,ix in enumerate(near):
        if ws is not None and not ws[j]: continue
        ix=np.array(ix,int)
        if len(ix)==0: continue
        Rj[j]=1/pw[ix].sum(); Acc[ix]+=Rj[j]
    return Acc
res={};BASE=1200/1.385
for k,L in [('main',BASE),('800',800/1.385),('1600',1600/1.385)]:
    Acc=run(L); agg=collections.defaultdict(lambda:[0,0,0])
    for i,a,w in zip(pa,Acc,pw): g=agg[i]; g[0]+=w; g[1]+=w*a; g[2]+=w*(a==0)
    res[k]={i:(g[0]/g[1] if g[1]>0 else None,100*g[2]/g[0]) for i,g in agg.items()}
    print(k,'residents beyond %',round(100*pw[Acc==0].sum()/pw.sum(),1))
# without Catholic chapels / only Protestant churches: second view for the advice
ws=np.array([c['g']!='C' for c in C]); Acc=run(BASE,ws); print('beyond, Protestant/evangelical only %',round(100*pw[Acc==0].sum()/pw.sum(),1))
ws=np.array([c['g']=='C' for c in C]); Acc=run(BASE,ws); print('beyond, Catholic only %',round(100*pw[Acc==0].sum()/pw.sum(),1))
pickle.dump(res,open(W+'access.pkl','wb')); pickle.dump((pts,pw,pa),open(W+'points.pkl','wb'))
