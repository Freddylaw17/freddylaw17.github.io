"""Church access per street (descriptive). Population spread evenly over each street's land area on a 250 m grid
(no dasymetric data), 2SFCA with Gaussian decay; also share of residents beyond 1 km straight-line of any church."""
import json,csv,math
from shapely.geometry import shape,Point,box
from shapely.prepared import prep
D='../data/'
B=json.load(open(D+'boundaries_osm_2026-11-26.geojson'))
cen=list(csv.DictReader(open(D+'streets_census2020.csv',encoding='utf-8-sig')))
pop={r['name_zh']:int(r['pop2020']) for r in cen if r['level']=='street' and r['district_zh']!='深汕合作区'}
streets=[(f['properties']['name_zh'],f['properties']['district_zh'],shape(f['geometry'])) for f in B['features'] if f['properties']['level']=='street' and f['properties']['district_zh']!='深汕合作区']  # Shenshan excluded per Freddy 26 Nov
LAT0=22.6; KX=111.32*math.cos(math.radians(LAT0)); KY=110.57
def km(a,b): return math.hypot((a[0]-b[0])*KX,(a[1]-b[1])*KY)
step=0.25; dx=step/KX; dy=step/KY
cells=[]
for n,d,g in streets:
    minx,miny,maxx,maxy=g.bounds; pg=prep(g); pts=[]
    y=miny+dy/2
    while y<maxy:
        x=minx+dx/2
        while x<maxx:
            if pg.contains(Point(x,y)): pts.append((x,y))
            x+=dx
        y+=dy
    if not pts: c=g.representative_point(); pts=[(c.x,c.y)]
    per=pop[n]/len(pts)
    cells+= [(n,p,per) for p in pts]
ch=[]
for fn,cat in [('phase1_registered_venues.csv','registered'),('phase1_map_only_venues.csv','map_only')]:
    for r in csv.DictReader(open(D+fn,encoding='utf-8-sig')):
        if r['lat'] and '深汕' not in r['district_zh']: ch.append(((float(r['lng']),float(r['lat'])),cat,r['name_zh']))
def gauss(d,d0):
    if d>d0: return 0.0
    return (math.exp(-0.5*(d/d0)**2)-math.exp(-0.5))/(1-math.exp(-0.5))
def run(d0,which):
    C=[c for c in ch if c[1] in which]
    # step 1
    R=[]
    for p,_,_ in C:
        demand=sum(w*gauss(km(p,q),d0) for _,q,w in cells if abs(q[0]-p[0])*KX<d0 and abs(q[1]-p[1])*KY<d0)
        R.append(1/demand if demand>0 else 0)
    # step 2 per cell
    out={}
    for n,q,w in cells:
        a=0.0; near=False
        for (p,_,_),r in zip(C,R):
            if abs(q[0]-p[0])*KX<d0 and abs(q[1]-p[1])*KY<d0:
                d=km(p,q); a+=r*gauss(d,d0); near = near or d<=1.0
        o=out.setdefault(n,[0,0,0]); o[0]+=w*a; o[1]+=w; o[2]+= w*(not near)
    return {n:(o[0]/o[1]*1e5, 100*o[2]/o[1]) for n,o in out.items()}
both=('registered','map_only')
A1=run(1.0,both); A3=run(3.0,both); R3=run(3.0,('registered',))
rows=[]
for n,d,g in streets:
    inside=sum(1 for p,c,_ in ch if g.contains(Point(*p)))
    rows.append(dict(name_zh=n,district_zh=d,pop2020=pop[n],churches_in_street=inside,
       churches_per_100k=round(inside/pop[n]*1e5,2),
       access_1km_per_100k=round(A1[n][0],3),pct_beyond_1km=round(A1[n][1],1),
       access_3km_per_100k=round(A3[n][0],3),access_3km_registered_only=round(R3[n][0],3)))
# Church Access Index: 0-100, higher = less access (percentile of low 3 km access, ties averaged), 50/50 with % beyond 1 km
def pct(vals,reverse=False):
    s=sorted(vals); return [100*(sum(1 for v in s if v<x)+0.5*(sum(1 for v in s if v==x)-1))/(len(s)-1) for x in vals]
a=[-r['access_3km_per_100k'] for r in rows]; b=[r['pct_beyond_1km'] for r in rows]
pa=pct(a); pb=pct(b)
for r,x,y in zip(rows,pa,pb): r['church_access_index']=round(0.5*x+0.5*y,1)
rows.sort(key=lambda r:-r['church_access_index'])
for i,r in enumerate(rows,1): r['rank']=i
f=csv.DictWriter(open(D+'streets_church_access.csv','w',newline='',encoding='utf-8-sig'),fieldnames=list(rows[0])); f.writeheader(); f.writerows(rows)
tot=sum(pop.values()); beyond=sum(r['pop2020']*r['pct_beyond_1km']/100 for r in rows)
print('cells',len(cells),'churches',len(ch),'city residents beyond 1 km: %.1f%% (%d)'%(100*beyond/tot,beyond))
for r in rows[:10]: print(r['rank'],r['district_zh'],r['name_zh'],r['pop2020'],r['churches_in_street'],r['pct_beyond_1km'],r['access_3km_per_100k'],r['church_access_index'])
