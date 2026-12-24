# Residents placed on addresses: each locality's RNPP residents (30 Sep 2026) shared equally over its addresses
# (BD-Adresses), then scaled so each area adds up to its STATEC 1 January 2026 figure.
import json,csv,pickle,collections,unicodedata,re,numpy as np
from shapely import wkt
from shapely.geometry import Point
from shapely.strtree import STRtree
def nz(s): s=unicodedata.normalize('NFKD',s or '').encode('ascii','ignore').decode().lower();return re.sub(r'[^a-z0-9]','',s)
A=json.load(open('/tmp/lx/areas.json'));G=[wkt.loads(a['geom']) for a in A];TR=STRtree(G)
R=list(csv.DictReader(open('/tmp/lx/raw/addresses.csv',encoding='utf-8-sig'),delimiter=';'))
LP={}
for x in csv.DictReader(open('/tmp/lx/raw/loc.csv',encoding='latin-1')): LP[(nz(x['COMMUNE']),nz(x['LOCALITE']))]=int(x['POPULATION'])
cnt=collections.Counter((nz(r['commune']),nz(r['localite'])) for r in R)
miss=[(k,v) for k,v in LP.items() if k not in cnt];print('locality residents without addresses',sum(v for k,v in miss),miss[:15])
pts=[]
for r in R:
    k=(nz(r['commune']),nz(r['localite']))
    w=LP.get(k,0)/cnt[k]
    if w<=0: continue
    la,lo=float(r['lat_wgs84']),float(r['lon_wgs84']);p=Point(lo,la)
    c=TR.query(p,predicate='within');ai=int(c[0]) if len(c) else int(TR.nearest(p))
    pts.append([la,lo,w,ai])
s=collections.Counter()
for la,lo,w,ai in pts: s[ai]+=w
pts=[(la,lo,w*A[ai]['pop']/s[ai],ai) for la,lo,w,ai in pts]
print(len(pts),'points',round(sum(p[2] for p in pts)),'areas without points',[A[i]['name'] for i in range(len(A)) if s[i]==0])
pickle.dump(pts,open('/tmp/lx/grid25.pkl','wb'))
