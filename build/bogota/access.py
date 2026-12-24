# Walking access by two-step floating catchment, residents on census blocks (manzanas), 1,200 m on foot -> straight line via the measured detour.
import pickle,numpy as np,collections,sys
from scipy.spatial import cKDTree
W='/tmp/bo/work/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']; blocks=A['blocks']
C=pickle.load(open(W+'cong.pkl','rb'))
DET=float(open(W+'detour.txt').read()) if __import__('os').path.exists(W+'detour.txt') else 1.385
pts=[];pw=[];pa=[];seen=collections.Counter()
for la,lo,p,i in blocks:
    if p>0: pts.append((lo*110300,la*110570)); pw.append(p); pa.append(i); seen[i]+=p
from shapely import vectorized
for i,a in enumerate(areas):   # rural residents: spread over a 300 m grid inside the sector
    rest=a['c']['TP27_PERSO']-seen[i]
    if rest<=20: continue
    g=a['geom'];x0,y0,x1,y1=g.bounds;st=300/110570;stx=300/110300
    X,Y=np.meshgrid(np.arange(x0+stx/2,x1,stx),np.arange(y0+st/2,y1,st)); X=X.ravel();Y=Y.ravel()
    m=vectorized.contains(g,X,Y) if len(X) else np.array([],bool)
    if m.sum()==0: c=g.representative_point(); X=np.array([c.x]);Y=np.array([c.y]);m=np.array([True])
    for x,y in zip(X[m],Y[m]): pts.append((x*110300,y*110570)); pw.append(rest/m.sum()); pa.append(i)
pts=np.array(pts);pw=np.array(pw);pa=np.array(pa)
print('points',len(pts),'residents',round(pw.sum()),'detour',DET)
cx=np.array([(c['lo']*110300,c['la']*110570) for c in C]); T=cKDTree(pts)
def run(L,ws=None):
    near=T.query_ball_point(cx,r=L); Acc=np.zeros(len(pts))
    for j,ix in enumerate(near):
        if ws is not None and not ws[j]: continue
        ix=np.array(ix,int)
        if len(ix)==0: continue
        Acc[ix]+=1/pw[ix].sum()
    return Acc
res={}
for k,Lm in [('main',1200),('800',800),('1600',1600)]:
    Acc=run(Lm/DET); agg=collections.defaultdict(lambda:[0,0,0])
    for i,a,w in zip(pa,Acc,pw): g=agg[i]; g[0]+=w; g[1]+=w*a; g[2]+=w*(a==0)
    res[k]={i:(g[0]/g[1] if g[1]>0 else None,100*g[2]/g[0]) for i,g in agg.items()}
    print(k,'residents beyond %',round(100*pw[Acc==0].sum()/pw.sum(),1))
for lab,ws in [('Catholic only',np.array([c['g']=='C' for c in C])),('Protestant and evangelical only',np.array([c['g'] not in 'CO' for c in C])),('Without online listings (Overture only)',np.array([c['ti']!='v' for c in C]))]:
    Acc=run(1200/DET,ws); print('beyond,',lab,round(100*pw[Acc==0].sum()/pw.sum(),1)); res['b_'+lab]=round(100*pw[Acc==0].sum()/pw.sum(),1)
pickle.dump(res,open(W+'access.pkl','wb'))
