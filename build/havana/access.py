# Walking access by two-step floating catchment: residents on H3 level-9 points (7 per 400 m hexagon, inside the
# district piece), 1,200 m on foot -> straight line via the measured street detour.
import pickle,numpy as np,collections,h3
from scipy.spatial import cKDTree
from shapely.geometry import Point
from shapely.prepared import prep
W='/tmp/hv/work/'
A=pickle.load(open(W+'areas.pkl','rb')); areas=A['areas']
C=pickle.load(open(W+'cong.pkl','rb'))
DET=float(open(W+'detour.txt').read())
pts=[];pw=[];pa=[]
for i,a in enumerate(areas):
    if a['pop']<=0: continue
    hx=a['id'].split('-')[0]; g=prep(a['geom'])
    ch=[h3.cell_to_latlng(c) for c in h3.cell_to_children(hx,9)]
    ch=[c for c in ch if g.contains(Point(c[1],c[0]))] or [(a['la'],a['lo'])]
    for la,lo in ch: pts.append((lo*102400,la*110700)); pw.append(a['pop']/len(ch)); pa.append(i)
pts=np.array(pts);pw=np.array(pw);pa=np.array(pa)
print('points',len(pts),'residents',round(pw.sum()),'detour',DET)
cx=np.array([(c['lo']*102400,c['la']*110700) for c in C]); T=cKDTree(pts)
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
    res['bt_'+k]=round(100*pw[Acc==0].sum()/pw.sum(),1)
    print(k,'residents beyond %',res['bt_'+k])
for lab,ws in [('Catholic only',np.array([c['g']=='C' for c in C])),('Protestant and evangelical only',np.array([c['g'] not in 'CO' for c in C])),('Without online listings (Overture only)',np.array([c['ti']!='v' for c in C]))]:
    Acc=run(1200/DET,ws); res['b_'+lab]=round(100*pw[Acc==0].sum()/pw.sum(),1); print('beyond,',lab,res['b_'+lab])
pickle.dump(res,open(W+'access.pkl','wb'))
