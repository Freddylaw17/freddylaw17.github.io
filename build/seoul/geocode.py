import json,re,collections,math,statistics,subprocess,time,urllib.parse
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
W='/tmp/seoul/'
C=json.load(open(W+'dir_churches.json'))
A=json.load(open(W+'raw/osm_addr.json'))['elements']
def ll(e): return (e['lat'],e['lon']) if 'lat' in e else ((e['center']['lat'],e['center']['lon']) if 'center' in e else None)
idx={};pcs=collections.defaultdict(list);sts=collections.defaultdict(list)
for e in A:
    t=e['tags'];p=ll(e)
    if not p: continue
    st=re.sub(r'\s','',t.get('addr:street',''));no=re.sub(r'^지하\s*','',t.get('addr:housenumber','')).strip();gu=t.get('addr:district','')
    if st and no: idx[(st,no)]=idx.get((st,no),[])+[(p,gu)]
    if t.get('addr:postcode'): pcs[t['addr:postcode']].append(p)
    if st: sts[(st,gu)].append(p)
nums=collections.defaultdict(list)
for (st,no),v in idx.items():
    try: n=int(no.split('-')[0])
    except ValueError: continue
    for p,g in v: nums[st].append((n,p,g))
D=json.load(open(W+'raw/dongs_osm.geojson'))['features'];polys=[shape(f['geometry']) for f in D];tree=STRtree(polys)
def where(la,lo):
    pt=Point(lo,la)
    for i in tree.query(pt):
        if polys[i].contains(pt): return i
    return None
cnt=collections.Counter()
for c in C:
    c['la']=c['lo']=None;c['p']='none'
    if c['st'] and c['no']:
        h=[p for p,g in idx.get((c['st'],c['no']),[]) if not g or not c['gu'] or g==c['gu']]
        if h: c['la'],c['lo']=h[0];c['p']='address'
    if c['p']=='none' and c['st'] and c['no']:
        try:
            n0=int(c['no'].split('-')[0])
            cand=[]
            for (st,no),v in byst.get(c['st'],{}).items() if False else []: pass
            best=None
            for no,p,g in nums.get(c['st'],[]):
                if c['gu'] and g and g!=c['gu']: continue
                d=abs(no-n0)
                if best is None or d<best[0]: best=(d,p)
            if best and best[0]<=20: c['la'],c['lo']=best[1];c['p']='near';c['dn']=best[0]
        except ValueError: pass
    if c['p']=='none' and c['pc'] and len(c['pc'])==5 and len(pcs.get(c['pc'],[]))>=1:
        P=pcs[c['pc']];c['la']=statistics.median(p[0] for p in P);c['lo']=statistics.median(p[1] for p in P);c['p']='postcode'
    if c['p']=='none' and c['st']:
        P=sts.get((c['st'],c['gu'])) or sts.get((c['st'],''))
        if P: c['la']=statistics.median(p[0] for p in P);c['lo']=statistics.median(p[1] for p in P);c['p']='street'
    cnt[c['p']]+=1
print(cnt)
json.dump(C,open(W+'dir_geo1.json','w'),ensure_ascii=False)
