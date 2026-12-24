# Merge Jakarta church sources into one list of congregations.
# Sources (all public):
#  d23 Satu Data Jakarta "Data Rumah Ibadah Tahun 2023" (Biro Pendidikan dan Mental Spiritual), jenis GEREJA: name, street address, kelurahan
#  d25 Satu Data Jakarta "Data Rumah Ibadah" 2024-2025, jenis GEREJA KRISTEN: name, address, kelurahan, coordinates
#  sv  Jakarta Satu survey layer "Rumah Ibadah Gereja" (Survey123, Dikmental): name, address, coordinates
#  bm  Jakarta Satu "Lokasi Rumah Ibadah" (Peta Dasar 1:1000 base map), REMARK=GEREJA: name, point
#  osm OpenStreetMap amenity=place_of_worship + religion=christian
import json,re,math,collections,unicodedata,sys
sys.path.insert(0,'/mnt/project-files/jakarta-church-map/build')
from shapely.geometry import shape,Point
from shapely.strtree import STRtree
DL='/tmp/jkt/dl/';W='/tmp/jkt/work/'
kel=json.load(open(DL+'kel.geojson'))['features']
KP=[shape(f['geometry']).buffer(0) for f in kel];KT=STRtree(KP)
def norm_k(s): return re.sub(r'[^A-Z]','',(s or '').upper().replace('KEP.','').replace('PULAU','P'))
KN={}
for i,f in enumerate(kel): KN.setdefault(norm_k(f["properties"]["WADMKD"]),[]).append(int(i))
import difflib
KEC=collections.defaultdict(list)
for i,f in enumerate(kel): KEC[norm_k(f['properties']['WADMKC'])].append(int(i))
def match_kel(kl,kc):
    s=(kl or '').upper().replace('KEL.',' ').replace('KEL ',' ')
    for a,b in (('KLP.','KELAPA '),('KLP ','KELAPA '),('CEMP.','CEMPAKA '),('KB.','KEBON '),('KB ','KEBON '),('TJ ','TANJUNG '),('TJ.','TANJUNG '),('P. ','PULO '),('UTATA','UTARA'),('UTRA','UTARA'),('KERAMAT','KRAMAT'),('KEBOON','KEBON'),('KEBUN','KEBON'),('TUGUH','TUGU'),('CILLINCING','CILINCING'),('LOBANG','LUBANG'),('PALMERIEM','PALMERIAM'),('RANGON','RANGGON'),('KUSUSMA','KUSUMA')):
        s=s.replace(a,b)
    n=norm_k(s)
    if n in KN: return KN[n][0] if len(KN[n])==1 else KN[n]
    pool=KEC.get(norm_k(kc)) or list(range(len(kel)))
    names={norm_k(kel[i]['properties']['WADMKD']):i for i in pool}
    pre=[i for k,i in names.items() if k.startswith(n) and len(n)>=4]
    if pre: return pre[0] if len(pre)==1 else pre
    m=difflib.get_close_matches(n,list(names),n=1,cutoff=0.8)
    if m: return names[m[0]]
    # kelurahan unknown: use the kecamatan's kelurahan as the candidate set
    return pool if KEC.get(norm_k(kc)) else None
def kel_at(la,lo):
    p=Point(lo,la)
    for i in KT.query(p):
        if KP[i].contains(p): return int(i)
    return None
from merge_util import ABBR,STOP,clean,expand
def toks(s): return {t for t in expand(s).split() if t not in STOP and len(t)>1 and not t.isdigit()}
def den(s):
    e=expand(s);m=re.match(r'((GEREJA|HURIA|BANUA) [A-Z ]+?)( JEMAAT| CABANG| POS| RESORT| RUNGGUN|$)',e)
    return m.group(1) if m else ''
def sim(a,b):
    A,B=toks(a),toks(b)
    da,db=den(a),den(b)
    if not A or not B:
        return 0.6 if da and da==db else 0
    j=len(A&B)/len(A|B)
    if da and db and da!=db and not (da in db or db in da): j*=0.5
    return j
def dist(a,b,c,d): return math.hypot((a-c)*110574,(b-d)*110400)
# -------- exclusions: non-Trinitarian or outside mainstream (see build notes)
EXCL=[(r'YEHUWA|JEHOVAH','Jehovah\u2019s Witnesses'),(r'ORANG.ORANG SUCI|LATTER.DAY|MORMON','Latter-day Saints'),(r'GEREJA YESUS SEJATI|TRUE JESUS','True Jesus Church (Oneness)'),
      (r'GEREJA DI JAKARTA|LOCAL CHURCH','The local churches (Witness Lee)'),(r'SHINCHEONJI|ALLAH IBU|WORLD MISSION SOCIETY','Shincheonji / WMSCOG'),(r'UNITARIAN|CHRISTIAN SCIENCE|AHLI ILMU PENGETAHUAN','Unitarian / Christian Science'),(r'SIDANG KERAJAAN','Jehovah\u2019s Witnesses'),(r'KSITIGARBHA|VIHARA|KLENTENG','Not a church (Buddhist or Chinese temple)')]
def excluded(n,t=None):
    s=clean(n)+' '+((t or {}).get('denomination','') or '').upper()
    if re.match(r'(YAYASAN|WISMA|SEKOLAH|KANTOR|ASRAMA|RUMAH SAKIT|MAKAM|MES |SEMINARI|SINODE)\b',clean(n)): return 'Not a congregation (office, school, hostel)'
    for p,why in EXCL:
        if re.search(p,s): return why
    if t and t.get('denomination') in ('jehovahs_witness','mormon','latter_day_saints','iglesia_ni_cristo','christian_science','unitarian'): return t['denomination']
    return None
recs=[];dropped=collections.Counter()
def add(src,sid,n,a,la,lo,k,extra=None):
    n=' '.join((n or '').split()).strip(' .,-')
    if not n: return
    x=excluded(n,(extra or {}).get('tags'))
    if x: dropped[x]+=1;return
    recs.append(dict(src=src,id=sid,n=n,a=' '.join((a or '').split()),la=la,lo=lo,k=k,x=extra or {}))
# d23
seen=set()
for r in json.load(open(DL+'data-rumah-ibadah-tahun-2023.json')):
    if not (r['jenis_tempat_ibadah'] or '').startswith('GEREJA'): continue
    key=(clean(r['nama_tempat_ibadah']),clean(r['alamat']))
    if key in seen: continue
    seen.add(key)
    add('d23','d23-'+r['id'],r['nama_tempat_ibadah'],r['alamat'],None,None,match_kel(r['kelurahan'],r['kecamatan']),{'kec':r['kecamatan']})
for r in json.load(open(DL+'data-rumah-ibadah.json')):
    if 'GEREJA' not in r['jenis_tempat_ibadah']: continue
    a,b=float(r['latitude'] or 0),float(r['longitude'] or 0)
    la,lo=(a,b) if a<0 else (b,a)
    if not(-6.45<la<-5.1 and 106.3<lo<107.1): la=lo=None
    add('d25','d25-'+r['id'],r['nama_tempat_ibadah'],r['alamat'],la,lo,None,{'yr':r['periode_data']})
for f in json.load(open(DL+'survey_gereja.json')):
    t=f['attributes'];g=f.get('geometry') or {}
    if 'percobaan' in (t.get('nama_rumah_ibadah') or '').lower() or not g: continue
    add('sv','sv-%d'%t['objectid'],t.get('nama_rumah_ibadah'),t.get('alamat_rumah_ibadah'),g.get('y'),g.get('x'),None,{'jenis':t.get('jenis_rumah_ibadah'),'bld':t.get('jenis_bangunan_rumah_ibadah'),'oth':t.get('lainnya_jenis')})
for f in json.load(open(DL+'lokasi_rumah_ibadah.json')):
    t=f['attributes']
    if t['REMARK']!='GEREJA': continue
    add('bm','bm-%d'%t['OBJECTID'],t['NAMOBJ'],'',f['geometry']['y'],f['geometry']['x'],None)
for typ,oid,la,lo,t in json.load(open(W+'osm_pow.json')):
    if la is None: continue
    nm=t.get('name') or t.get('name:id') or t.get('name:en')
    if not nm: continue
    addr=' '.join(x for x in [t.get('addr:street',''),('No. '+t['addr:housenumber']) if t.get('addr:housenumber') else ''] if x)
    add('osm',typ[0]+str(oid),nm,addr,la,lo,None,{'tags':t,'web':t.get('website') or t.get('contact:website') or '','bld':typ=='w' or typ=='r'})
print('records',collections.Counter(r['src'] for r in recs),'dropped',dict(dropped))
for r in recs:
    if r['la'] is not None:
        r['k']=kel_at(r['la'],r['lo'])
# Keep only records inside DKI Jakarta (OSM extract and base map reach a little past the border)
recs=[r for r in recs if not (r['la'] is not None and r['k'] is None)]
# -------- cluster point records (osm, bm, d25, sv)
pts=[r for r in recs if r['la'] is not None]
par=list(range(len(pts)))
def f_(i):
    while par[i]!=i: par[i]=par[par[i]];i=par[i]
    return i
for i in range(len(pts)):
    for j in range(i+1,len(pts)):
        a,b=pts[i],pts[j]
        if a['src']==b['src'] and a['src']!='d25': continue
        d=dist(a['la'],a['lo'],b['la'],b['lo'])
        if d>400: continue
        s=sim(a['n'],b['n'])
        if (d<=60 and s>=0.34) or (d<=150 and s>=0.5) or (d<=400 and s>=0.75) or (d<=25 and (s>0 or not toks(a['n']) or not toks(b['n']))):
            par[f_(i)]=f_(j)
G=collections.defaultdict(list)
for i,r in enumerate(pts): G[f_(i)].append(r)
clusters=list(G.values())
print('point clusters',len(clusters))
# -------- attach d23 (no coordinates) to clusters by name within the same or a neighbouring kelurahan
def kset(k):
    if k is None: return set()
    return set(k) if isinstance(k,list) else {k}
NB={}
for i,p in enumerate(KP):
    NB[i]={j for j in KT.query(p.buffer(0.002)) if j!=i}
d23=[r for r in recs if r['src']=='d23']
PLACE=set()
for f in kel:
    for k in ('WADMKD','WADMKC'): PLACE|=set(clean(f['properties'][k]).split())
PLACE|=set('BARU LAMA INDAH PERMAI CITY RESIDENCE KOMPLEK BLOK JAYA PLAZA MALL TOWER APARTEMEN HOTEL RUKO PONDOK KELAPA GADING TAMAN'.split())
used=0
npc=len(clusters)
for r in d23:
    ks=kset(r['k']);near=set().union(*[NB[k] for k in ks]) if ks else set()
    best=None;bs=0
    for c in clusters[:npc]:
        ck=set().union(*[kset(x['k']) for x in c])
        if not (ck&ks) and not (ck&near): continue
        s=max(sim(r['n'],x['n']) for x in c)
        # same street helps
        if r['a'] and any(x['a'] and clean(x['a'])[:12]==clean(r['a'])[:12] for x in c): s+=0.2
        if not (ck&ks): s-=0.1
        elif toks(r['n'])-PLACE and any(toks(r['n'])<=toks(x['n']) and (not den(r['n']) or not den(x['n']) or den(r['n'])==den(x['n'])) for x in c): s=max(s,0.6)
        if s>bs: bs,best=s,c
    if best is not None and bs>=0.5:
        best.append(r);used+=1
    else:
        clusters.append([r])
print('d23 matched to a mapped point',used,'of',len(d23))
# -------- street placement for d23-only clusters
ST=json.load(open(W+'streets.json'))
def street_of(a):
    a=clean(a)
    m=re.search(r'\b(?:JL|JLN|JALAN|GG|GANG)\s+(.+?)(?:\s+(?:NO|NOMOR|BLOK|KAV|RT|RW|KM|LT|LANTAI|KEL|KEC|KAVLING)\b|$)',a)
    if not m: return None
    s=m.group(1).strip()
    s=re.sub(r'\s+\d+[A-Z]?$','',s) if not re.search(r'\b(RAYA|I|II|III|IV|V)$',s) else s
    return s
def place_street(r):
    st=street_of(r['a'])
    if not st or r['k'] is None: return None
    ks=kset(r['k'])
    polys=[KP[k].buffer(0.0015) for k in ks]
    for cand in ('JALAN '+st,'JL. '+st,'JL '+st,'GANG '+st,'GG. '+st,st):
        P=ST.get(cand)
        if not P: continue
        inside=[p for p in P if any(pg.contains(Point(p[1],p[0])) for pg in polys)]
        if inside:
            la=sum(p[0] for p in inside)/len(inside);lo=sum(p[1] for p in inside)/len(inside)
            # snap to the street point nearest that middle
            q=min(inside,key=lambda p:dist(p[0],p[1],la,lo))
            return q,cand
    return None
cong=[];nst=0;nar=0;nnone=0
PR={'osm':0,'sv':1,'d25':2,'bm':3,'d23':4}
for c in clusters:
    c.sort(key=lambda r:PR[r['src']])
    srcs=sorted({r['src'] for r in c},key=lambda s:PR[s])
    # display name: prefer the government register's fuller name when present (d23/d25/sv), else OSM, else base map
    nm=None
    for s in ('d25','d23','sv','osm','bm'):
        for r in c:
            if r['src']==s and toks(r['n']): nm=r['n'];break
        if nm: break
    nm=nm or c[0]['n']
    addr=next((r['a'] for r in sorted(c,key=lambda r:{'d25':0,'d23':1,'sv':2,'osm':3,'bm':4}[r['src']]) if r['a'] and len(r['a'])>5),'')
    p=next((r for r in c if r['la'] is not None),None)
    if p:
        la,lo,k=p['la'],p['lo'],p['k']
        how='building' if p['src']=='osm' and p['x'].get('bld') else ('map' if p['src'] in('osm','bm') else 'gps')
    else:
        r=c[0];res=place_street(r)
        if res:
            (la,lo),_=res;k=kel_at(la,lo);how='street';nst+=1
            if k is None or (kset(r['k']) and k not in kset(r['k']) and k not in set().union(*[NB[x] for x in kset(r['k'])])): k=None
            if k is None: res=None
        if not res:
            ks=sorted(kset(r['k']))
            if len(ks)==1:
                k=ks[0];pt=KP[k].representative_point();la,lo=pt.y,pt.x;how='area';nar+=1
            else:
                la=lo=k=None;how='none';nnone+=1
    web=next((r['x'].get('web') for r in c if r['x'].get('web')),'')
    tags=next((r['x'].get('tags') for r in c if r['x'].get('tags')),{}) or {}
    cong.append(dict(n=nm,a=addr,la=la,lo=lo,k=k,p=how,src=srcs,names=sorted({r['n'] for r in c})[:6],w=web,dtag=tags.get('denomination',''),ids=[r['id'] for r in c],yr=next((r['x'].get('yr') for r in c if r['x'].get('yr')),'')))
print('congregations',len(cong),'street',nst,'area',nar,'none',nnone)
print(collections.Counter('+'.join(c['src']) for c in cong).most_common(20))
json.dump(cong,open(W+'cong_raw.json','w'),ensure_ascii=False)
json.dump(dict(dropped),open(W+'dropped.json','w'))
