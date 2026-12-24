# Walking access by two-step floating catchment, residents on census blocks (manzanas), 1,200 m on foot -> straight line via the measured detour.
import pickle,numpy as np,collections,sys
from scipy.spatial import cKDTree
W='/tmp/sc/work/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']; blocks=A['blocks']
C=pickle.load(open(W+'cong.pkl','rb'))
DET=float(open(W+'detour.txt').read())
KX=92700;KY=110900
pts=np.array([(lo*KX,la*KY) for la,lo,p,i in blocks]); pw=np.array([p for la,lo,p,i in blocks],float); pa=np.array([i for la,lo,p,i in blocks])
print('points',len(pts),'residents',round(pw.sum()),'detour',DET)
cx=np.array([(c['lo']*KX,c['la']*KY) for c in C]); T=cKDTree(pts)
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
    res['tot_'+k]=round(100*pw[Acc==0].sum()/pw.sum(),1); print(k,'residents beyond %',res['tot_'+k])
for lab,ws in [('Catholic only',np.array([c['g']=='C' for c in C])),('Protestant and evangelical only',np.array([c['g'] not in 'CO' for c in C])),('Without online listings (Overture only)',np.array([c['ti']!='v' for c in C]))]:
    Acc=run(1200/DET,ws); res['b_'+lab]=round(100*pw[Acc==0].sum()/pw.sum(),1); print('beyond,',lab,res['b_'+lab])
pickle.dump(res,open(W+'access.pkl','wb'))
