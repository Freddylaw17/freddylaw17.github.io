import csv, math, json, statistics
# --- Baidu BD-09MC -> BD-09 (inverse Mercator, Baidu MCBAND coefficients) ---
MCBAND=[12890594.86,8362377.87,5591021,3481989.83,1678043.12,0]
MC2LL=[[1.410526172116255e-08,8.98305509648872e-06,-1.9939833816331,200.9824383106796,-187.2403703815547,91.6087516669843,-23.38765649603339,2.57121317296198,-0.03801003308653,17337981.2],
[-7.435856389565537e-09,8.983055097726239e-06,-0.78625201886289,96.32687599759846,-1.85204757529826,-59.36935905485877,47.40033549296737,-16.50741931063887,2.28786674699375,10260144.86],
[-3.030883460898826e-08,8.98305509983578e-06,0.30071316287616,59.74293618442277,7.357984074871,-25.38371002664745,13.45380521110908,-3.29883767235584,0.32710905363475,6856817.37],
[-1.981981304930552e-08,8.983055099779535e-06,0.03278182852591,40.31678527705744,0.65659298677277,-4.44255534477492,0.85341911805263,0.12923347998204,-0.04625736007561,4482777.06],
[3.09191371068437e-09,8.983055096812155e-06,6.995724062e-05,23.10934304144901,-0.00023663490511,-0.6321817810242,-0.00663494467273,0.03430082397953,-0.00466043876332,2555164.4],
[2.890871144776878e-09,8.983055095805407e-06,-3.068298e-08,7.47137025468032,-3.53937994e-06,-0.02145144861037,-1.234426596e-05,0.00010322952773,-3.23890364e-06,826088.5]]
def mc2bd(x,y):
    ay=abs(y)
    for i,b in enumerate(MCBAND):
        if ay>=b: c=MC2LL[i]; break
    lng=c[0]+c[1]*abs(x); t=ay/c[9]
    lat=c[2]+c[3]*t+c[4]*t**2+c[5]*t**3+c[6]*t**4+c[7]*t**5+c[8]*t**6
    return (lng if x>=0 else -lng),(lat if y>=0 else -lat)
XP=math.pi*3000/180
def bd2gcj(lng,lat):
    x,y=lng-0.0065,lat-0.006
    z=math.sqrt(x*x+y*y)-0.00002*math.sin(y*XP); th=math.atan2(y,x)-0.000003*math.cos(x*XP)
    return z*math.cos(th), z*math.sin(th)
A=6378245.0; EE=0.00669342162296594323
def _tl(x,y):
    r=-100+2*x+3*y+0.2*y*y+0.1*x*y+0.2*math.sqrt(abs(x))
    r+=(20*math.sin(6*x*math.pi)+20*math.sin(2*x*math.pi))*2/3
    r+=(20*math.sin(y*math.pi)+40*math.sin(y/3*math.pi))*2/3
    r+=(160*math.sin(y/12*math.pi)+320*math.sin(y*math.pi/30))*2/3; return r
def _tg(x,y):
    r=300+x+2*y+0.1*x*x+0.1*x*y+0.1*math.sqrt(abs(x))
    r+=(20*math.sin(6*x*math.pi)+20*math.sin(2*x*math.pi))*2/3
    r+=(20*math.sin(x*math.pi)+40*math.sin(x/3*math.pi))*2/3
    r+=(150*math.sin(x/12*math.pi)+300*math.sin(x/30*math.pi))*2/3; return r
def wgs2gcj(lng,lat):
    dl=_tl(lng-105,lat-35); dg=_tg(lng-105,lat-35); rl=lat/180*math.pi
    m=1-EE*math.sin(rl)**2; sm=math.sqrt(m)
    dl=dl*180/((A*(1-EE))/(m*sm)*math.pi); dg=dg*180/(A/sm*math.cos(rl)*math.pi)
    return lng+dg, lat+dl
def gcj2wgs(lng,lat):
    w=[lng,lat]
    for _ in range(30):
        g=wgs2gcj(*w); d=(g[0]-lng,g[1]-lat); w=[w[0]-d[0],w[1]-d[1]]
        if abs(d[0])<1e-10 and abs(d[1])<1e-10: break
    return w
def bdmc2wgs(x,y,scale=100.0):
    # Baidu web search returns BD-09 Mercator in centimetres
    return gcj2wgs(*bd2gcj(*mc2bd(x/scale,y/scale)))
def dist(a,b):
    R=6371008.8; p1,p2=math.radians(a[1]),math.radians(b[1]); dp=p2-p1; dl=math.radians(b[0]-a[0])
    h=math.sin(dp/2)**2+math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2; return 2*R*math.asin(math.sqrt(h))
if __name__=='__main__':
    # round-trip self-test
    for p in [(114.0418,22.5711),(113.88,22.58),(115.3,22.8)]:
        g=wgs2gcj(*p); w=gcj2wgs(*g); assert dist(p,w)<0.01, (p,w)
    print('round-trip gcj<->wgs ok (<1 cm)')
